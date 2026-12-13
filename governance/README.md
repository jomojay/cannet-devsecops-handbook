# Governance: making the security pipeline impossible to skip

Handbook chapter 07.1.

| Path | What it does |
| --- | --- |
| `github/org-ruleset-*.json` | Organisation rulesets: default branch protection, Tier 0 two-approval rule, immutable release tags, push restrictions on security config and key material |
| `github/apply_rulesets.sh` | Creates or updates the rulesets by name (dry run by default) |
| `github/check_branch_protection.py` | Nightly drift check and audit evidence: rules in effect on every default branch |
| `github/production-environment.sh` | Production environment: required reviewers, no self-review, protected branches only |
| `github/CODEOWNERS.example` | DevSecOps owns pipeline and security files; AppSec owns auth, crypto and payments code |
| `security-workflows/.github/workflows/cannet-required-security.yml` | The required workflow every pull request runs (lives in its own protected repository) |
| `security-workflows/azure-pipelines/cannet-security-template.yml` | Azure DevOps extends template enforced by the Required template check |
| `azure-devops/set_branch_policies.sh` | Azure Repos branch policies on main |
| `azure-devops/deny_bypass_permissions.sh` | Denies bypass, force push and policy editing |
| `azure-devops/required-template-check.json` | Required template check body for production service connections and environments |

The matching Sentinel rule is `detections/scm-guardrail-tampering.kql`.
