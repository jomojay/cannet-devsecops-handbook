# Skill primers

Companion to the "Skill primers" tab of handbook chapter 19. Each primer is one sitting (45 to 90 minutes) and
prepares you for the portfolio projects that use the skill.

| Folder | Primer | Used in |
| --- | --- | --- |
| `kql/` | KQL: five queries over twelve synthetic sign-ins, with checked answers | PP-09 |
| `bicep/` | Bicep: a compile error, an insecure storage account and the bank's version, scanned | PP-05, PP-06 |
| `kubernetes/` | Kubernetes: a quick deployment and a hardened one, scanned and run through admission policies | PP-07 |
| `cvss/` | CVSS 4.0: score a finding, change one metric at a time, watch the score move | PP-04, PP-08 |

The threat-modelling primer needs no files: it uses the PP-01 lab kit.

Verified on 13 December 2026: Bicep 0.49.2, Checkov 3.4.14, Kyverno CLI 1.16.1 and the `cvss` 3.6 library produced the
`expected-*` files here. There is no Kusto engine in the verification workspace, so the KQL answers in
`kql/expected-results.txt` were checked with an equivalent Python calculation over the same twelve rows.
