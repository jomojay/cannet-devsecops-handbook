# Compliance mapping

Handbook chapter 02 explains the model; this folder is its machine-readable form.

- `control-map.yaml`: the 20 CanNet engineering controls (`CNB-01` to `CNB-20`), the handbook chapter that
  teaches each one, the evidence an auditor asks for, and its reference in each framework.
- `profiles/<region>.yaml`: which frameworks apply in a region, the regulators, the incident clocks and the
  cloud region defaults. `eu` is the Global Edition default; `nigeria` matches the Nigeria Edition.
- `tools/check_profile.py`: prints a profile's evidence matrix (`--csv`) and fails if a control has no mapping
  for that profile. Run it in CI when you change either file.

## Adding a region

1. Copy `profiles/eu.yaml` to `profiles/<region>.yaml` and fill in regulators, clocks and region defaults.
2. Add each new framework key to `frameworks:` in `control-map.yaml` and a mapping for it on every control.
3. Run `python compliance/tools/check_profile.py <region>` until it reports no gaps.
4. Cite the primary source for every clock in the pull request description.

Regulatory deadlines were checked on 13 December 2026. Re-check them before relying on them; laws change.
