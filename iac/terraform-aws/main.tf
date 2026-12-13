# CanNet Remit Europe on AWS (eu-west-1): the AWS equivalent of the Azure landing zone pieces.
# Handbook chapters 05, 09, 10, 11. Training version: deploy only into a sandbox account.
#
#   terraform init && terraform plan -var 'admin_role_arn=arn:aws:iam::111111111111:role/platform-admin'

terraform {
  required_version = ">= 1.9"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = {
      owner              = "platform-engineering"
      dataClassification = "confidential"
      environment        = var.environment
      business           = "cannet-remit-europe"
    }
  }
}

variable "region" {
  type    = string
  default = "eu-west-1"
}

variable "environment" {
  type    = string
  default = "lab"
}

variable "admin_role_arn" {
  type        = string
  description = "IAM role (assumed through IAM Identity Center) allowed to administer EKS"
}

variable "azs" {
  type        = list(string)
  description = "Pinned availability zones, so the subnet layout never changes silently"
  default     = ["eu-west-1a", "eu-west-1b", "eu-west-1c"]
}

data "aws_caller_identity" "current" {}

# ---------- KMS: customer-managed key with rotation (chapter 09) ----------
resource "aws_kms_key" "workload" {
  description             = "CanNet Remit Europe workload data key"
  enable_key_rotation     = true
  rotation_period_in_days = 365
  deletion_window_in_days = 30
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AccountAdmin"
        Effect    = "Allow"
        Principal = { AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
      },
      {
        Sid       = "AllowCloudWatchLogs"
        Effect    = "Allow"
        Principal = { Service = "logs.${var.region}.amazonaws.com" }
        Action    = ["kms:Encrypt*", "kms:Decrypt*", "kms:ReEncrypt*", "kms:GenerateDataKey*", "kms:Describe*"]
        Resource  = "*"
      }
    ]
  })
}

resource "aws_kms_alias" "workload" {
  name          = "alias/cnb-remit-${var.environment}"
  target_key_id = aws_kms_key.workload.key_id
}

# ---------- Network: private subnets only for workloads (chapter 05) ----------
resource "aws_vpc" "workload" {
  cidr_block           = "10.60.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "cnb-remit-${var.environment}" }
}

resource "aws_default_security_group" "deny_all" {
  vpc_id = aws_vpc.workload.id
  # No ingress or egress rules: the default security group denies everything.
}

resource "aws_subnet" "private" {
  count                   = 3
  vpc_id                  = aws_vpc.workload.id
  cidr_block              = cidrsubnet(aws_vpc.workload.cidr_block, 4, count.index)
  availability_zone       = var.azs[count.index]
  map_public_ip_on_launch = false
  tags = {
    Name                              = "private-${count.index}"
    "kubernetes.io/role/internal-elb" = "1"
  }
}

resource "aws_cloudwatch_log_group" "flow" {
  name              = "/cnb/vpc-flow/${var.environment}"
  retention_in_days = 365
  kms_key_id        = aws_kms_key.workload.arn
}

resource "aws_iam_role" "flow" {
  name = "cnb-vpc-flow-${var.environment}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "vpc-flow-logs.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "flow" {
  role = aws_iam_role.flow.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"]
      Resource = "${aws_cloudwatch_log_group.flow.arn}:*"
    }]
  })
}

resource "aws_flow_log" "workload" {
  vpc_id          = aws_vpc.workload.id
  traffic_type    = "ALL"
  log_destination = aws_cloudwatch_log_group.flow.arn
  iam_role_arn    = aws_iam_role.flow.arn
}

# ---------- EKS: private endpoint, secrets envelope-encrypted with KMS (chapter 11) ----------
resource "aws_iam_role" "eks" {
  name = "cnb-eks-cluster-${var.environment}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "eks.amazonaws.com" }
      Action    = ["sts:AssumeRole", "sts:TagSession"]
    }]
  })
}

resource "aws_iam_role_policy_attachment" "eks" {
  role       = aws_iam_role.eks.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

resource "aws_eks_cluster" "remit" {
  name     = "cnb-remit-${var.environment}"
  role_arn = aws_iam_role.eks.arn
  version  = "1.33"

  vpc_config {
    subnet_ids              = aws_subnet.private[*].id
    endpoint_private_access = true
    endpoint_public_access  = false
  }

  access_config {
    authentication_mode                         = "API"
    bootstrap_cluster_creator_admin_permissions = false
  }

  encryption_config {
    resources = ["secrets"]
    provider {
      key_arn = aws_kms_key.workload.arn
    }
  }

  enabled_cluster_log_types = ["api", "audit", "authenticator", "controllerManager", "scheduler"]

  depends_on = [aws_iam_role_policy_attachment.eks]
}

resource "aws_eks_access_entry" "admin" {
  cluster_name  = aws_eks_cluster.remit.name
  principal_arn = var.admin_role_arn
}

resource "aws_eks_access_policy_association" "admin" {
  cluster_name  = aws_eks_cluster.remit.name
  principal_arn = var.admin_role_arn
  policy_arn    = "arn:aws:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy"
  access_scope {
    type = "cluster"
  }
}

# ---------- WAF for the public API (chapters 05, 13.2) ----------
resource "aws_wafv2_web_acl" "api" {
  name  = "cnb-remit-api-${var.environment}"
  scope = "REGIONAL"

  default_action {
    allow {}
  }

  rule {
    name     = "aws-common"
    priority = 10
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        vendor_name = "AWS"
        name        = "AWSManagedRulesCommonRuleSet"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "aws-common"
      sampled_requests_enabled   = true
    }
  }

  rule {
    name     = "known-bad-inputs"
    priority = 20
    override_action {
      none {}
    }
    statement {
      managed_rule_group_statement {
        vendor_name = "AWS"
        name        = "AWSManagedRulesKnownBadInputsRuleSet"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "known-bad-inputs"
      sampled_requests_enabled   = true
    }
  }

  rule {
    name     = "rate-limit-per-ip"
    priority = 30
    action {
      block {}
    }
    statement {
      rate_based_statement {
        limit              = 600
        aggregate_key_type = "IP"
      }
    }
    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "rate-limit"
      sampled_requests_enabled   = true
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "cnb-remit-api"
    sampled_requests_enabled   = true
  }
}

resource "aws_cloudwatch_log_group" "waf" {
  # The name must start with aws-waf-logs- for WAF to deliver to it
  name              = "aws-waf-logs-cnb-remit-${var.environment}"
  retention_in_days = 365
  kms_key_id        = aws_kms_key.workload.arn
}

resource "aws_wafv2_web_acl_logging_configuration" "api" {
  resource_arn            = aws_wafv2_web_acl.api.arn
  log_destination_configs = [aws_cloudwatch_log_group.waf.arn]
  redacted_fields {
    single_header {
      name = "authorization"
    }
  }
}

output "eks_cluster_name" {
  value = aws_eks_cluster.remit.name
}

output "kms_key_arn" {
  value = aws_kms_key.workload.arn
}
