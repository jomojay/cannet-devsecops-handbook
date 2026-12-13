# PP-03 lab kit: build the secure pipeline

The step-by-step guide is handbook chapter 19, project **PP-03 Build the secure pipeline**. This folder
holds everything the guide uses.

| Folder | What it is | When you use it |
| --- | --- | --- |
| `starter/` | CardHub API: a small FastAPI card service with tests, a secure Terraform file, `sonar-project.properties`, `.gitleaks.toml` and the four-gate workflow `.github/workflows/security.yml` | Steps 1 to 5: copy it into your own `cardhub-api` repository |
| `bad-changes/` | A deliberately insecure feature: a hard-coded key, TLS verification off, unsafe YAML parsing, a vulnerable PyYAML pin and a public storage account. `apply_bad_changes.sh` copies it in | Step 6: open the red pull request |
| `solution/` | The fixed versions and an extra test file | Step 8, after you have tried the fix yourself |
| `expected-output/` | Real output from gitleaks 8.30.1, pip-audit, Checkov 3.4 and pytest, captured on 13 December 2026 against these exact files, plus an example SBOM | Compare with what you see; versions or new advisories can change the counts slightly |

Run the gates on your laptop before pushing (optional but fast):

```bash
cd starter
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt pip-audit checkov
pytest --cov=app                       # 5 passed, 100% coverage
pip-audit -r requirements.txt          # No known vulnerabilities found
checkov -d deploy/terraform --quiet    # Passed checks: 12, Failed checks: 0, Skipped checks: 3
gitleaks git .                         # no leaks found (install from github.com/gitleaks/gitleaks/releases)
```
