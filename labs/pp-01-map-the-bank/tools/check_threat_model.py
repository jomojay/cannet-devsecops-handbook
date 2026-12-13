#!/usr/bin/env python3
"""Lint the PP-01 threat model, security requirements and hardened design (handbook PP-01).

Usage:
  python tools/check_threat_model.py threat-model.md security-requirements.md [diagrams/source/hardened.mmd]

Exit code 0 when every rule passes, 1 otherwise. It checks structure and traceability, not judgement:
a model can pass and still be weak, so a reviewer still reads it.

Rules:
  * no TODO left; trust boundaries, assets and entry points named in section 1
  * at least 12 threats, all six STRIDE letters, risk = likelihood x impact
  * every threat names a component (C01..) or flow (F01..) from as-built-facts.md
  * every threat has a decision, a control and a requirement ID; every requirement has an Acceptance line
  * with the hardened diagram: every threat you decided to Mitigate with risk 6 or more appears in it (T01, T02 ...)
  * section 5 maps each of the bank's known weaknesses W1 to W12 to your threat IDs, or says "missed"
"""
import re
import sys
from pathlib import Path

STRIDE = {"S": "Spoofing", "T": "Tampering", "R": "Repudiation",
          "I": "Information disclosure", "D": "Denial of service", "E": "Elevation of privilege"}
MIN_THREATS = 12
MIN_REQUIREMENTS = 5
HIGH_RISK = 6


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


def main(tm_path: str, req_path: str, hardened_path: str | None) -> int:
    tm, req = Path(tm_path).read_text(encoding="utf-8"), Path(req_path).read_text(encoding="utf-8")
    errors, notes = [], []

    if "TODO" in tm or "TODO" in req:
        errors.append("Remove every TODO before you submit")
    for word in ("trust boundar", "asset", "entry point"):
        if not re.search(word, tm, re.I):
            errors.append(f"Section 1 must list the {word.replace('boundar', 'boundaries')}")

    threats = table(tm, "What can go wrong")
    if threats is None:
        errors.append("No 'What can go wrong' table found")
        threats = []
    ids, letters, risk = [], set(), {}
    for r in threats:
        if len(r) < 7 or not r[0]:
            continue
        tid, where, stride, likelihood, impact = r[0], r[1], r[2].upper(), r[4], r[5]
        ids.append(tid)
        if not re.search(r"\b[CF]\d{2}\b", where):
            errors.append(f"{tid}: name the component (C01..) or flow (F01..) from as-built-facts.md")
        if re.fullmatch(r"[STRIDE][STRIDE ,/]*", stride):
            letters.update(re.findall(r"[STRIDE]", stride))
        else:
            errors.append(f"{tid}: STRIDE column must use the letters S, T, R, I, D or E")
        if not (likelihood.isdigit() and impact.isdigit()):
            errors.append(f"{tid}: likelihood and impact must be numbers 1 to 3")
        elif r[6] != str(int(likelihood) * int(impact)):
            errors.append(f"{tid}: risk should be likelihood x impact = {int(likelihood) * int(impact)}, found '{r[6]}'")
        else:
            risk[tid] = int(r[6])
    if len(set(ids)) != len(ids):
        errors.append("Threat IDs must be unique")
    if len(ids) < MIN_THREATS:
        errors.append(f"Found {len(ids)} threats; at least {MIN_THREATS} are required")
    missing = [STRIDE[c] for c in "STRIDE" if c not in letters]
    if missing:
        errors.append("No threat covers: " + ", ".join(missing))

    decisions = table(tm, "What are we going to do") or []
    decided = {r[0]: r for r in decisions if r and r[0]}
    to_design = []
    for tid in ids:
        d = decided.get(tid)
        if not d:
            errors.append(f"{tid}: no decision in section 3")
        elif len(d) < 4 or not d[2] or not d[3]:
            errors.append(f"{tid}: decision needs a control and a requirement ID")
        elif d[1].lower().startswith("mitigate") and risk.get(tid, 0) >= HIGH_RISK:
            to_design.append(tid)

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

    design = "not checked (pass the hardened diagram as a third argument)"
    if hardened_path:
        hard = Path(hardened_path).read_text(encoding="utf-8")
        shown = set(re.findall(r"\bT\d{2}\b", hard))
        absent = [t for t in to_design if t not in shown]
        design = f"{len(to_design) - len(absent)}/{len(to_design)} high-risk threats placed"
        if "TODO" in hard:
            errors.append("Remove every TODO from the hardened diagram")
        if absent:
            errors.append("Hardened design does not show a control for: " + ", ".join(absent)
                          + " (label the control, for example 'mitigates T03')")

    coverage = table(tm, "Coverage")
    found = 0
    if coverage is None:
        errors.append("Section 5 'Coverage against the known weaknesses' is missing")
    else:
        rows = {r[0]: r for r in coverage if r and re.fullmatch(r"W\d{1,2}", r[0])}
        for n in range(1, 13):
            row = rows.get(f"W{n}")
            if not row or len(row) < 3 or not row[2]:
                errors.append(f"Coverage: W{n} needs your threat IDs or 'missed'")
            elif re.search(r"\bT\d{2}\b", row[2]):
                found += 1

    print(f"Threats: {len(ids)} | STRIDE categories covered: {len(letters)}/6 | "
          f"Requirements: {len(reqs)} | Acceptance tests: {accept}")
    print(f"Hardened design: {design} | Known weaknesses you found: {found}/12")
    for n in notes:
        print("NOTE  " + n)
    for e in errors:
        print("FAIL  " + e)
    print("RESULT: " + ("PASS" if not errors else f"FAIL ({len(errors)} problem(s))"))
    return 0 if not errors else 1


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else None))
