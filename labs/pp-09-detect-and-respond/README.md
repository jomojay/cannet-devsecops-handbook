# PP-09 lab kit: Detect and respond

Companion to handbook project PP-09 (chapter 19).

| Path | What it does |
| --- | --- |
| `tools/kql_lint.py` | Checks KQL detection rules for balanced brackets and quotes, known pipe operators, and `let` definitions |
| `tools/regulator_clock.py` | Computes the DORA, GDPR, NYDFS and CBN notification deadlines from one "aware" timestamp |
| `templates/runbook.md`, `templates/tabletop.md` | Fill these in for steps 4 and 5 |
| `test/test_clock.py` | Tests for the clock calculator |
| `expected-output/` | Real output of the lint, the clock and the tests |

Copy the two rules you will deploy from `detections/break-glass-sign-in.kql` and `detections/scm-guardrail-tampering.kql`
in the companion repository.

Verified on 13 December 2026: the KQL linter passes all seven shipped rules; the clock calculator's four tests pass;
its worked example (aware 02:10Z, classified 03:00Z) gives DORA initial at 07:00Z as the first deadline. Microsoft
Sentinel itself is not run here (it needs an Azure workspace), so the Sentinel screens in the guide are illustrations.
