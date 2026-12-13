# Storage for CardHub statement PDFs (lab). Secure by default: the IaC gate should pass.
terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "lab" {
  name     = "rg-cardhub-lab"
  location = "westeurope"
}

resource "azurerm_storage_account" "statements" {
  # Documented exceptions, reviewed by DevSecOps. Each names the reason and where the control lives instead.
  #checkov:skip=CKV2_AZURE_33:Lab has no virtual network; production adds a private endpoint (iac/bicep/modules/spoke.bicep)
  #checkov:skip=CKV2_AZURE_1:Lab uses Microsoft-managed keys; production uses a customer-managed key in Key Vault
  #checkov:skip=CKV_AZURE_33:No queues are created in this account, so queue logging does not apply
  name                            = "stcardhublab001"
  resource_group_name             = azurerm_resource_group.lab.name
  location                        = azurerm_resource_group.lab.location
  account_tier                    = "Standard"
  account_replication_type        = "GRS"
  min_tls_version                 = "TLS1_2"
  https_traffic_only_enabled      = true
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = false
  shared_access_key_enabled       = false
  local_user_enabled              = false

  blob_properties {
    delete_retention_policy {
      days = 30
    }
    container_delete_retention_policy {
      days = 30
    }
    versioning_enabled = true
  }

  sas_policy {
    expiration_period = "01.00:00:00"
  }
}
