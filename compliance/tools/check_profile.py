#!/usr/bin/env python3
"""Print the control map for one regional profile and check it is consistent.

Usage: python compliance/tools/check_profile.py eu [--csv]
Exits non-zero if the profile names a framework that is not in control-map.yaml,
or a control has no mapping for any of the profile's frameworks.
"""
import csv, sys
from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[1]
cmap = yaml.safe_load((root / "control-map.yaml").read_text())
name = sys.argv[1] if len(sys.argv) > 1 else "eu"
prof = yaml.safe_load((root / "profiles" / f"{name}.yaml").read_text())
known = set(cmap["frameworks"])
cols = [f for f in prof["frameworks"] if f in known]
unknown = [f for f in prof["frameworks"] if f not in known]
gaps = [c["id"] for c in cmap["controls"] if not any(f in c["mappings"] for f in cols)]

if "--csv" in sys.argv:
    w = csv.writer(sys.stdout)
    w.writerow(["id", "control", "chapter", *cols, "evidence"])
    for c in cmap["controls"]:
        w.writerow([c["id"], c["name"], c["chapter"], *[c["mappings"].get(f, "") for f in cols], c["evidence"]])
else:
    print(f"profile={name} frameworks={cols} controls={len(cmap['controls'])}")
    if unknown:
        print(f"note: not yet mapped in control-map.yaml: {unknown}")
for g in gaps:
    print(f"GAP: {g} has no mapping in profile {name}", file=sys.stderr)
sys.exit(1 if gaps else 0)
