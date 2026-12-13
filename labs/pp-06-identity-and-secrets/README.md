# PP-06 lab kit: Remove the secrets

Companion to handbook project PP-06 (chapter 19).

| Path | What it does |
| --- | --- |
| `tools/setup_oidc.sh` | App registration with a federated credential for ONE repository environment; Contributor plus a condition-limited RBAC Administrator role on ONE resource group; no client secret (dry run by default) |
| `.github/workflows/deploy.yml` | Logs in to Azure with OIDC, deploys `infra/kv-app.bicep` (what-if first) and the app |
| `infra/kv-app.bicep` | Key Vault in RBAC mode, App Service with a system-assigned managed identity, the Key Vault Secrets User role for that identity, and a Key Vault reference |
| `app/` | A tiny Flask app that proves it can read the secret two ways, without ever showing it |
| `templates/` | `leak-drill.md` and `pim-design.md` to fill in |
| `expected-output/` | Real output from the checks below |

Verified on 13 December 2026: `kv-app.bicep` compiles (Bicep 0.49.2); Checkov 3.4.14: 18 passed, 6 failed, and the
six are deliberate lab shortcuts explained in the guide (public endpoints, no zone redundancy); the app's 4 offline
tests pass with pinned, current dependencies (pip-audit: no known vulnerabilities); `setup_oidc.sh` passes ShellCheck
and its dry run is captured; the workflow parses as valid YAML. Nothing was deployed to Azure or run on GitHub from this
workspace, so the Azure and GitHub screens in the guide are illustrations.
