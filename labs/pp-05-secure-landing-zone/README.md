# PP-05 lab kit: Deploy a secure landing zone

Companion to handbook project PP-05 (chapter 19). Uses the landing zone in `iac/bicep/` and the guardrails in
`policy/azure-policy/cannet-guardrails.json`.

| Path | What it does |
| --- | --- |
| `tools/budget.bicep` | Monthly budget on the lab resource group with alerts at 50%, 80% (actual) and 100% (forecast) |
| `tools/create_guardrails.sh` | Creates five CanNet guardrail definitions, one initiative, and assigns it to a resource group (dry run by default) |
| `tools/teardown.sh` | Deletes the policy assignment and the lab resource groups |
| `expected-output/checkov-clean.txt` | Checkov on the compiled landing zone: 40 passed, 0 failed |
| `expected-output/guardrails-dry-run.txt` | What `create_guardrails.sh` would run |

Verified on 13 December 2026: both Bicep files compile with Bicep 0.49.2; Checkov 3.4.14 with `iac/bicep/.checkov.yaml`
reports 40 passed and 0 failed; the shell scripts pass ShellCheck; the guardrail script's dry run is real output.
Nothing was deployed to Azure from this workspace: deployment, policy denials and Defender for Cloud screens are yours to capture.

Checkov first reported 5 failures on the compiled template. Each was reviewed: in every case the control exists but
Checkov looks for it in a different place. The reasons are recorded in `iac/bicep/.checkov.yaml`.
