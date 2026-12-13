# PP-02 lab kit: Lock the main branch

Companion to handbook project PP-02 (chapter 19). Works on **GitHub Free** with a **public** repository.

| Path | What it does |
| --- | --- |
| `rulesets/main-branch.json` | Repository ruleset for `main`: no deletion, no force push, linear history, pull request with review, the four PP-03 checks required |
| `rulesets/release-tags.json` | Release tags `v*` cannot be moved or deleted |
| `tools/apply_repo_rulesets.sh` | Creates or updates both rulesets on one repository (dry run by default; `APPROVALS=0` for solo learners) |
| `tools/try_bypasses.sh` | Tries six ways round the rules and records each result in a CSV |
| `tools/check_repo_rules.py` | Asks GitHub which rules are really in effect on `main` and writes audit evidence |
| `test/` | The simulated remote and mock `gh` used to test the two scripts without touching GitHub |
| `expected-output/` | Output of the tests above |

**Why repository rulesets, not organisation rulesets?** Organisation rulesets, the `workflows` rule and
push rulesets need GitHub Team or Enterprise. CanNet uses them (`governance/github/` in this repository);
this lab gives you the same protection on one repository for free, and the handbook explains the gap.

**How this kit was tested (13 December 2026):** the rulesets are valid JSON in the shape of the GitHub REST API;
`check_repo_rules.py` was run against a local server returning a protected and an unprotected branch;
`try_bypasses.sh` was run against a local Git remote whose hook rejects what the rulesets reject, with a
mock `gh`, once with protection (all six BLOCKED) and once without (ALLOWED reported, exit code 1).
The rejection wording in `expected-output/*simulated*` copies GitHub's format; on GitHub you will see the
same rule names, possibly with more detail lines.
