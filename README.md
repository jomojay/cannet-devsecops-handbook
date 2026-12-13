# CanNet Bank DevSecOps, SSDLC and AppSec Handbook: companion repository

Working files for the **CanNet Bank DevSecOps, SSDLC and AppSec Handbook**, a beginner-friendly,
applied guide to securing software and its cloud deployment in a regulated bank.

CanNet Bank is a **fictional** Nigerian commercial bank (retail digital banking, Verve and Mastercard
debit cards, USD cards, open banking APIs, SME SaaS, and an EU diaspora subsidiary). Every name,
address, IP range, finding and figure here is invented for training. The scenarios are modelled on
real engagements in regulated banking, with all identifying details removed.

Regulatory context covered: CBN Risk-Based Cybersecurity Framework (2024), Nigeria Data Protection
Act 2023 and GAID 2025, PCI DSS v4.0.1, ISO/IEC 27001:2022, CIS Controls v8.1, NIST CSF 2.0 and the
EU AI Act. Cloud: Azure first, with AWS equivalents.

## What is here

| Folder | Contents | Handbook chapter |
| --- | --- | --- |
| `pipelines/` | GitHub Actions and Azure DevOps secure pipelines (secrets, SonarCloud SAST, Trivy SCA and SBOM, Checkov IaC, image scan, cosign signing, SLSA provenance, ZAP DAST, DefectDojo publishing). Every action pinned to a commit SHA | 07, 08 |
| `iac/bicep/` | Azure landing zone: hub with Azure Firewall Premium, PCI spoke, Key Vault with private endpoint, private AKS, WAF policy. Compiles with Bicep 0.49 and passes Checkov | 05, 09, 10, 11 |
| `iac/terraform-aws/` | AWS equivalents: KMS, private VPC with flow logs, private EKS with secrets encryption, WAF with logging. Passes Checkov | 05, 10 |
| `policy/` | Azure Policy guardrail definitions and Kyverno admission policies (registry allow list, cosign signature verification, pod hardening) | 10, 11 |
| `k8s/` | Hardened Kubernetes baseline for a PCI workload | 11 |
| `scripts/defectdojo/` | Scan re-import script and the DefectDojo to SolarWinds Service Desk bridge | 12 |
| `detections/` | Microsoft Sentinel KQL analytics rules | 14 |
| `secure-coding/` | Vulnerable and fixed Python and JavaScript samples with tests | 06 |
| `threat-models/` | STRIDE template, CardHub and credit model worked examples | 04, 15 |
| `pentest/` | Rules of engagement, scope sheet, report template, checklists for web, API, mobile, SaaS, cloud-native and integration testing | 13 |
| `templates/` | Security requirements, DPIA screening, release gate, risk exception | 03, 04, 12 |
| `labs/` | Ten hands-on labs for the 90-day onboarding path | 17 |

## Quick start

```bash
git clone https://github.com/jomojay/cannet-devsecops-handbook && cd cannet-devsecops-handbook
(cd secure-coding/python && pip install pytest && pytest -q)
(cd secure-coding/javascript && node --test)
bicep build iac/bicep/main.bicep --stdout > /tmp/main.json && checkov -f /tmp/main.json --framework arm
checkov -d iac/terraform-aws -d k8s
```

## Safety

Deploy infrastructure only into sandbox subscriptions or accounts. Run attack tools only against the
deliberately vulnerable lab applications listed in `labs/`, or systems you have written permission
to test.

## Contributing

Corrections and improvements are welcome through pull requests. Keep examples fictional, keep
regulatory statements sourced, and pin any new GitHub Action to a full commit SHA.
