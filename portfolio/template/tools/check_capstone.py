#!/usr/bin/env python3
"""Capstone checker (handbook chapter 19).

Checks projects/capstone/ in your portfolio repository and scores it against the structural part of the
rubric (60 of 100 points). The other 40 points are the walkthrough itself, judged by a person.

Usage (from the root of your portfolio repository):
    python tools/check_capstone.py [--root .] [--folder projects/capstone]

What it checks:
  * programme-summary.md: all twelve weaknesses W1 to W12, each with a project, a control and an evidence
    path that exists in the repository; three next actions; at least one accepted risk
  * control-evidence.csv: the CSV from compliance/tools/check_profile.py with a "my_evidence" column;
    at least 10 controls point to an evidence path that exists
  * metrics.md: at least three rows with a number and an existing source path
  * README.md: all seven sections, no TODO, and a recording link starting with https://
Exit code 0 when all structural checks pass.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

SECTIONS = ["Problem", "What I built", "Architecture", "Evidence", "Results", "What I learned", "How to reproduce"]


def table_rows(md, first_col_pattern):
    rows = []
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and re.fullmatch(first_col_pattern, cells[0]):
                rows.append(cells)
    return rows


def exists(root, cell):
    """A cell may hold a path, a markdown link or several paths separated by commas or semicolons."""
    paths = re.findall(r"\(([^)]+)\)", cell) or re.split(r"[;,]\s*", cell)
    paths = [p.strip().strip("`") for p in paths if p.strip() and p.strip().upper() != "TODO"]
    return bool(paths) and all((root / p).exists() for p in paths), paths


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--root", default=".")
    a.add_argument("--folder", default="projects/capstone")
    o = a.parse_args()
    root = Path(o.root).resolve()
    cap = root / o.folder
    score, problems = 0, []

    def award(points, ok, label, why=""):
        nonlocal score
        score += points if ok else 0
        print(f"{'PASS' if ok else 'FAIL'}  {points:>2}  {label}" + (f"  ({why})" if why and not ok else ""))
        if not ok:
            problems.append(label)

    # 1. programme summary (25 points)
    ps = (cap / "programme-summary.md")
    md = ps.read_text() if ps.exists() else ""
    rows = {r[0]: r for r in table_rows(md, r"W\d{1,2}")}
    missing = [f"W{i}" for i in range(1, 13) if f"W{i}" not in rows]
    award(5, ps.exists() and not missing, "Programme summary covers W1 to W12",
          f"missing {', '.join(missing)}" if missing else "file not found")
    bad = []
    for wid, r in rows.items():
        if len(r) < 6 or "TODO" in " ".join(r[2:5]) or not re.search(r"PP-\d\d", r[2]):
            bad.append(wid)
            continue
        ok, _ = exists(root, r[4])
        if not ok:
            bad.append(wid)
    award(15, rows and not bad and not missing, "Every weakness has a project, a control and evidence that exists",
          f"check {', '.join(bad)}")
    nxt = re.search(r"(?s)## The three things I would do next(.*?)(?:\n## |\Z)", md)
    acc = re.search(r"(?s)## Risks I accepted.*?(?:\n## |\Z)", md)
    nxt_ok = bool(nxt) and len(re.findall(r"^\s*\d\.\s+\S", nxt.group(1), re.M)) >= 3 and "TODO" not in nxt.group(1)
    acc_ok = bool(acc) and "TODO" not in acc.group(0) and re.search(r"^\s*-\s+\S", acc.group(0), re.M)
    award(5, nxt_ok and bool(acc_ok), "Next actions and accepted risks written")

    # 2. control evidence (15 points)
    ce = cap / "control-evidence.csv"
    linked = 0
    if ce.exists():
        with ce.open(newline="") as f:
            rd = csv.DictReader(f)
            has_col = "my_evidence" in (rd.fieldnames or [])
            for row in rd:
                if has_col and row.get("my_evidence") and exists(root, row["my_evidence"])[0]:
                    linked += 1
    else:
        has_col = False
    award(5, ce.exists() and has_col, "control-evidence.csv has a my_evidence column")
    award(10, linked >= 10, "At least 10 controls linked to evidence that exists", f"{linked} linked")

    # 3. metrics (10 points)
    me = cap / "metrics.md"
    mrows = table_rows(me.read_text(), r"(?!Metric)(?!-+)[^|]+") if me.exists() else []
    good = [r for r in mrows if len(r) >= 3 and re.search(r"\d", r[1]) and exists(root, r[2])[0]]
    award(10, len(good) >= 3, "Three metrics with a number and an existing source", f"{len(good)} valid")

    # 4. README (10 points)
    rd = cap / "README.md"
    txt = rd.read_text() if rd.exists() else ""
    secs = [s for s in SECTIONS if not re.search(rf"^##\s+{re.escape(s)}\s*$", txt, re.M)]
    award(5, rd.exists() and not secs and "TODO" not in txt, "README complete, no TODO",
          f"missing {', '.join(secs)}" if secs else "TODO left")
    award(5, bool(re.search(r"https://[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", txt)), "Walkthrough recording linked")

    print(f"\nStructural score: {score}/60 (the walkthrough itself is worth the other 40)")
    print("RESULT: " + ("READY TO PRESENT" if not problems else f"{len(problems)} item(s) to fix"))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
