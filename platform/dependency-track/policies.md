# CanNet Dependency-Track policies (chapter 08.1)

Create each policy in **Policy Management > Policies**, scope it to the portfolio (or the tags shown),
and add one condition with subject **Expression**. Test it with the editor's preview against a real
project before saving. Expressions use CEL as documented in the Dependency-Track v5 reference
("Condition expressions").

| Policy | Violation type | State | Scope | Expression |
| --- | --- | --- | --- | --- |
| Critical vulnerability | Security | FAIL | All projects | `vulns.exists(v, v.severity == "CRITICAL")` |
| Known exploited (KEV) | Security | FAIL | All projects | Use the KEV condition subject (5.1+) or the KEV filter in the editor |
| High on internet-facing | Security | WARN | Tag `internet-facing` | `"internet-facing" in project.tags && vulns.exists(v, v.severity == "HIGH")` |
| Copyleft in distributed apps | License | FAIL | Tag `distributed` (mobile app, SDKs) | `!component.is_internal && !spdx_expr_allows(has(component.license_expression) ? component.license_expression : component.resolved_license.id, ["MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD"])` |
| Unlicensed component | License | WARN | All projects | `!component.is_internal && !has(component.license_expression) && !has(component.resolved_license.id)` |
| Abandoned dependency | Operational | WARN | All projects | Use the built-in **Age** subject: older than 2 years |
| Integrity mismatch | Operational | FAIL | All projects | Use the built-in integrity subject (v5): hash differs from the upstream registry |

Rules of use

- FAIL blocks the release job: the pipeline calls `GET /api/v1/violation/project/{uuid}` after upload
  and stops if any FAIL is unsuppressed.
- A suppression is a risk decision: it needs an analysis comment, a link to the DefectDojo risk
  acceptance and an expiry date in the comment. AppSec reviews suppressions monthly.
