# CanNet Bank DevSecOps, SSDLC and AppSec Handbook: companion repository

Working files for the **CanNet Bank DevSecOps, SSDLC and AppSec Handbook**, a beginner-friendly,
applied guide to securing software and its cloud deployment in a regulated bank.

CanNet Bank is a **fictional** bank: an EU-licensed credit institution headquartered in Dublin, with a
London branch, a US payments subsidiary (CanNet Payments Inc.) and an engineering hub in Lagos. Every
name, address, IP range, finding and figure here is invented for training. The scenarios are modelled
on real engagements in regulated banking, with all identifying details removed.

Global baseline: NIST CSF 2.0, ISO/IEC 27001:2022, CIS Controls v8.1, PCI DSS v4.0.1, SOC 2, EU DORA,
GDPR, the EU AI Act, NIST AI RMF and ISO/IEC 42001. Regional profiles: EU, UK, US (NYDFS Part 500)
and Nigeria (CBN and NDPA). Cloud: Azure first, with AWS equivalents.

## Editions

One repository serves every edition of the handbook. The engineering controls are the same
everywhere; only the regulatory mapping and a few defaults change, and those live in `compliance/`.

| Edition | Handbook | Repository state | Default profile |
| --- | --- | --- | --- |
| Global Edition 1.0 (December 2026) | Global Edition doc | `main` | `compliance/profiles/eu.yaml` |
| Nigeria Edition 1.0 (December 2026) | Nigeria Edition doc | branch `edition/nigeria-v1.0` (frozen) | `compliance/profiles/nigeria.yaml` |

Switching region means choosing a profile, not a branch:

```bash
python compliance/tools/check_profile.py us          # which frameworks and clocks apply
python compliance/tools/check_profile.py eu --csv > control-map-eu.csv   # evidence matrix for auditors
```

and setting the region defaults the profile lists (`allowedLocations` in the Azure Policy assignment,
`location` and `prefix` in `iac/bicep/main.bicepparam`, `region` in `iac/terraform-aws`).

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
| `threat-models/` | Bank-wide threat model (17 attack surfaces), STRIDE template, CardHub and credit model worked examples | 04, 04.1, 15 |
| `pentest/` | Rules of engagement, scope sheet, report template, checklists for web, API, mobile, SaaS, cloud-native and integration testing | 13 |
| `templates/` | Security requirements, DPIA screening, release gate, risk exception | 03, 04, 12 |
| `compliance/` | Unified control map (20 controls mapped to NIST CSF, ISO 27001, CIS, PCI DSS, SOC 2, DORA, GDPR, CBN, NDPA), regional profiles and a profile checker | 02 |
| `tools/publish/` | `fullbleed_cover.py`: turns the doc's Word export into a print-ready edition with a borderless A4 cover | Front matter |
| `assets/cover/` | Typeset A4 covers (HTML source, render script, PDF, PNG) for each edition | Front matter |
| `governance/` | Organisation rulesets, CODEOWNERS, required security workflow, Azure DevOps branch policies and bypass denial, drift check | 07.1 |
| `platform/` | SonarQube Cloud, Dependency-Track and DefectDojo configuration as code, plus the ingestion scripts | 07.2, 08.1, 12.1 |
| `labs/` | Hands-on lab kits with starter code, bad changes, solution and real expected output (pilot: `labs/pp-03-secure-pipeline`) |
| `portfolio/` | Ten portfolio projects: a template repository for readers, the project specification and a progress checker | 19 |
| `labs/` | Ten hands-on labs for the 90-day onboarding path | 17 |

## Build your own portfolio

Readers build ten projects in their own public repository and track progress to 100%: see `portfolio/README.md` and handbook chapter 19.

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

New regions are added as a profile in `compliance/profiles/` plus a column in
`compliance/control-map.yaml`; never as a fork or long-lived branch. Corrections and improvements are welcome through pull requests. Keep examples fictional, keep
regulatory statements sourced, and pin any new GitHub Action to a full commit SHA.
