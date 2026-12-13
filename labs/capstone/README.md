# Capstone lab kit: present CanNet's security programme

Companion to the capstone in handbook chapter 19. Do it when PP-01 to PP-10 are at 100%.

| Path | What it holds |
| --- | --- |
| `templates/` | `programme-summary.md`, `metrics.md`, `slides-outline.md` and the capstone `README.md` to copy into `projects/capstone/` |
| `tools/check_capstone.py` | Scores the structural 60 of 100 points: every weakness mapped to evidence that exists, controls linked, metrics sourced |
| `rubric.md` | The full 100-point rubric, the bands, and the optional Distinction |
| `worked-example/` | A complete capstone built only from real outputs of the ten lab kits. It scores 60/60 |
| `expected-output/` | The checker run on the blank templates (5/60) and on the worked example (60/60) |

Verified on 13 December 2026. The worked example is honest about what a lab cannot show: its residual-risk column names
every control that was designed but not deployed (Front Door, Managed HSM, ExpressRoute, AWS logs).
