# PP-01 lab kit: Map the bank

Companion to handbook project PP-01 (chapter 19). Everything here was checked on 13 December 2026.

| Folder | What it holds |
| --- | --- |
| `starter/` | Copy into `projects/PP-01-map-the-bank/` in your portfolio: diagram skeletons (Mermaid), a CardHub threat model with two worked rows, and requirements with one worked example |
| `tools/check_threat_model.py` | Lints your threat model and requirements: at least 12 threats, all six STRIDE categories, risk arithmetic, a decision and requirement for every threat, an acceptance test for every requirement |
| `solution/` | Reference answer. Open it only after your own version passes the checker |
| `expected-output/` | What the checker prints for the starter (fails) and the solution (passes) |

```bash
python tools/check_threat_model.py threat-model.md security-requirements.md
```

The Mermaid sources render on GitHub automatically, and at https://mermaid.live, where you can export PNG.
Every `.mmd` file in this kit was parsed with Mermaid 11 without errors.
