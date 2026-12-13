# Capstone metrics

| Metric | Value | Source | What it means |
| --- | --- | --- | --- |
| Problems blocked before merge in one careless pull request | 5 problems in 3 categories (1 leaked key, 2 PyYAML CVEs, 11 storage misconfigurations) | projects/PP-03-secure-pipeline/evidence/red-1-gitleaks.txt; projects/PP-03-secure-pipeline/evidence/red-2-pip-audit.txt; projects/PP-03-secure-pipeline/evidence/red-3-checkov.txt | None of them reached main; each was fixed at source |
| Pentest findings closed by retest | 5 of 5 (exploitable before, 0 after) | projects/PP-08-pentest-a-bank-api/evidence/findings-before.txt; projects/PP-08-pentest-a-bank-api/evidence/retest-after.txt | The partner API's authorisation and logic flaws are proven closed, not just claimed |
| SLA compliance | 80% (8 of 10), 2 breaches escalated | projects/PP-04-vulnerability-hub/metrics.md | Two late findings need the product owner today; the trend matters more than the percentage |
