# PP-01 lab kit: Map the bank

Companion to handbook project PP-01 (chapter 19). Everything here was checked on 13 December 2026.

You are handed CanNet Bank as it was built, with nothing marked as wrong. You threat model it, design the hardened
bank from your own threats, and only then compare your findings with the bank's twelve known weaknesses.

| Folder | What it holds |
| --- | --- |
| `starter/as-built/` | The bank as built: `as-built.mmd` and `as-built-facts.md` (components C01 to C19, flows F01 to F16). Nigeria edition readers use the `-nigeria` files |
| `starter/` | Copy into `projects/PP-01-map-the-bank/` in your portfolio: a threat model with two worked threats, a hardened-design skeleton and requirements with two worked examples |
| `tools/check_threat_model.py` | Checks completeness and traceability: 12 or more threats, all six STRIDE letters, risk arithmetic, every threat tied to a component or flow, every high-risk threat shown in the hardened design, every requirement testable, coverage against W1 to W12 |
| `solution/` | Reference answer, including the as-built diagram with trust boundaries marked. Open it only after your own version passes the checker |
| `expected-output/` | What the checker prints for the starter (fails) and the solution (passes) |

```bash
python tools/check_threat_model.py threat-model.md security-requirements.md diagrams/source/hardened.mmd
```

The Mermaid sources render on GitHub inside Markdown files, and at https://mermaid.live, where you can export PNG.
Every `.mmd` file in this kit was parsed with Mermaid 11 without errors.
