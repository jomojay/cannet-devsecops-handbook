#!/usr/bin/env python3
"""Lint a STRIDE threat model and its security requirements (handbook PP-01).

Usage: python tools/check_threat_model.py threat-model.md security-requirements.md
Exit code 0 when every rule passes, 1 otherwise. It checks structure, not judgement:
a model can pass and still be weak, so a reviewer still reads it.
"""
import re
import sys

STRIDE = {"S": "Spoofing", "T": "Tampering", "R": "Repudiation",
          "I": "Information disclosure", "D": "Denial of service", "E": "Elevation of privilege"}
MIN_THREATS = 12
MIN_REQUIREMENTS = 5


def table(md: str, heading: str):
    """Return the rows (list of cell lists) of the first table after a heading containing `heading`."""
    m = re.search(r"^#+ .*" + re.escape(heading) + r".*$", md, re.M | re.I)
    if not m:
        return None
    rows = []
    for line in md[m.end():].splitlines():
        s = line.strip()
        if s.startswith("#"):
            break
        if s.startswith("|"):
            rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows[2:] if len(rows) >= 2 else []


def main(tm_path: str, req_path: str) -> int:
    tm, req = open(tm_path, encoding="utf-8").read(), open(req_path, encoding="utf-8").read()
    errors, notes = [], []

    if "TODO" in tm or "TODO" in req:
        errors.append("Remove every TODO before you submit")
    if not re.search(r"trust boundar", tm, re.I):
        errors.append("Section 1 must name your trust boundaries")
    if not re.search(r"```mermaid|\.png|\.svg|\.drawio|\.excalidraw", tm):
        errors.append("Section 1 must include or link a data flow diagram")

    threats = table(tm, "What can go wrong")
    if threats is None:
        errors.append("No 'What can go wrong' table found")
        threats = []
    ids, letters = [], set()
    for r in threats:
        if len(r) < 7 or not r[0]:
            continue
        tid, stride, likelihood, impact = r[0], r[2].upper(), r[4], r[5]
        ids.append(tid)
        if re.fullmatch(r"[STRIDE][STRIDE ,/]*", stride):
            letters.update(re.findall(r"[STRIDE]", stride))
        else:
            errors.append(f"{tid}: STRIDE column must use the letters S, T, R, I, D or E")
        if not (likelihood.isdigit() and impact.isdigit()):
            errors.append(f"{tid}: likelihood and impact must be numbers 1 to 3")
        elif r[6] != str(int(likelihood) * int(impact)):
            errors.append(f"{tid}: risk should be likelihood x impact = {int(likelihood) * int(impact)}, found '{r[6]}'")
    if len(set(ids)) != len(ids):
        errors.append("Threat IDs must be unique")
    if len(ids) < MIN_THREATS:
        errors.append(f"Found {len(ids)} threats; at least {MIN_THREATS} are required")
    missing = [STRIDE[c] for c in "STRIDE" if c not in letters]
    if missing:
        errors.append("No threat covers: " + ", ".join(missing))

    decisions = table(tm, "What are we going to do") or []
    decided = {r[0]: r for r in decisions if r and r[0]}
    for tid in ids:
        d = decided.get(tid)
        if not d:
            errors.append(f"{tid}: no decision in section 3")
        elif len(d) < 4 or not d[2] or not d[3]:
            errors.append(f"{tid}: decision needs a mitigation and a requirement ID")

    reqs = re.findall(r"^#+\s*(SR-\d+)", req, re.M)
    accept = len(re.findall(r"^\s*[-*]?\s*\**Acceptance", req, re.M | re.I))
    if len(reqs) < MIN_REQUIREMENTS:
        errors.append(f"Found {len(reqs)} requirements (SR-nn headings); at least {MIN_REQUIREMENTS} are required")
    if accept < len(reqs):
        errors.append(f"{len(reqs) - accept} requirement(s) have no Acceptance test")
    used = set(re.findall(r"SR-\d+", tm))
    for r in reqs:
        if r not in used:
            notes.append(f"{r} is not linked from any threat (allowed, but say why)")

    print(f"Threats: {len(ids)} | STRIDE categories covered: {len(letters)}/6 | "
          f"Requirements: {len(reqs)} | Acceptance tests: {accept}")
    for n in notes:
        print("NOTE  " + n)
    for e in errors:
        print("FAIL  " + e)
    print("RESULT: " + ("PASS" if not errors else f"FAIL ({len(errors)} problem(s))"))
    return 0 if not errors else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
