# CanNet Microsoft Sentinel analytics rules

Handbook chapter 14. Each `.kql` file is one scheduled analytics rule. The header comment gives the
rule name, severity, frequency, lookback and MITRE ATT&CK mapping to use when you create the rule.

| File | Detects | Severity |
| --- | --- | --- |
| `break-glass-sign-in.kql` | Any sign-in by an emergency access account | High |
| `pim-owner-activation.kql` | Owner or User Access Administrator activated through PIM | Medium |
| `keyvault-unexpected-reader.kql` | A secret read by an identity that is not the vault's own workload | High |
| `aks-exec-into-prod.kql` | `kubectl exec` or `attach` into a production namespace | Medium |
| `customer-credential-stuffing.kql` | Many failed logins across many customers from one device or IP | High |
| `virtual-card-velocity.kql` | More than 2 virtual USD cards created by one customer in 24 hours | High |
| `scm-guardrail-tampering.kql` | Ruleset, branch protection or pipeline check changed, or a policy bypassed, in GitHub or Azure DevOps | High |

Table and field names follow the Azure diagnostic settings used in `iac/bicep/`. Application events
come from the custom table `CannetAppEvents_CL`, fed by a data collection rule that masks card
numbers before ingestion. Test every rule in the Logs blade against 14 days of data before enabling it.
