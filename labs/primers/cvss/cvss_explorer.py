#!/usr/bin/env python3
"""CVSS 4.0 primer: score a finding, then change one metric at a time and watch the score move.

Usage: pip install cvss==3.6 && python cvss_explorer.py ["CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N"]
Default vector: the PP-08 BOLA finding (any partner reads any account).
"""
import sys

from cvss import CVSS4

BASE = sys.argv[1] if len(sys.argv) > 1 else "CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N"
CHANGES = [
    ("PR", "N", "no login needed at all"),
    ("PR", "H", "only an administrator could do it"),
    ("AV", "A", "attacker must be on the same network segment"),
    ("UI", "A", "a victim must click something"),
    ("VI", "H", "attacker can also change the data"),
    ("SC", "H", "a connected system's data is exposed too"),
]


def with_metric(vector, key, value):
    parts = vector.split("/")
    return "/".join(p if not p.startswith(key + ":") else f"{key}:{value}" for p in parts)


def show(label, vector):
    c = CVSS4(vector)
    print(f"{c.base_score:>4}  {c.severity:<8}  {label}")


print(f"Base vector: {BASE}\n")
show("as found", BASE)
print()
for key, value, why in CHANGES:
    show(f"{key}:{value}  ({why})", with_metric(BASE, key, value))
