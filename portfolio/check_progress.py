#!/usr/bin/env python3
"""Score your CanNet portfolio repository: 0 to 100% per project and overall (handbook chapter 19).

Run from the root of YOUR portfolio repository (created from portfolio/template/):
    python tools/check_progress.py                 # print the scorecard
    python tools/check_progress.py --update-readme # also rewrite the progress table in README.md
    python tools/check_progress.py --strict        # exit 1 unless every project is 100%

It only checks what can be checked from files: that the deliverables exist, contain what they
should, and that each project README has every section filled in. Quality is for your reviewers.
"""
import argparse, glob, os, re, sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
START, END = "<!-- progress:start -->", "<!-- progress:end -->"


def check(root: Path, c: dict, sections: list) -> bool:
    path = root / c["path"]
    t = c["type"]
    if t == "file":
        return path.is_file() and path.stat().st_size > 0
    if t == "glob":
        return any(Path(p).is_file() for p in glob.glob(str(path)))
    if t == "mincount":
        return len([p for p in glob.glob(str(path)) if Path(p).is_file()]) >= c["min"]
    if t == "contains":
        return path.is_file() and c["phrase"].lower() in path.read_text(errors="ignore").lower()
    if t == "readme":
        if not path.is_file():
            return False
        text = path.read_text(errors="ignore")
        if "TODO" in text:
            return False
        for s in sections:
            m = re.search(rf"^## {re.escape(s)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
            if not m or len(m.group(1).strip()) < 40:
                return False
        return True
    raise ValueError(f"unknown check type {t}")


def bar(pct: int) -> str:
    full = pct // 10
    return "█" * full + "░" * (10 - full)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(HERE / "projects.yaml"))
    ap.add_argument("--root", default=".")
    ap.add_argument("--update-readme", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    spec = yaml.safe_load(open(a.spec))
    root = Path(a.root)
    rows, total = [], 0
    for p in spec["projects"]:
        folder = root / p["folder"]
        score, missing = 0, []
        for c in p["checks"]:
            if check(folder, c, spec["readme_sections"]):
                score += c["weight"]
            else:
                missing.append(c["desc"])
        total += score
        rows.append((p, score, missing))
    overall = round(total / len(rows))
    print(f"CanNet portfolio: {overall}% overall\n")
    for p, s, miss in rows:
        print(f"{p['id']} {bar(s)} {s:3d}%  {p['title']}")
        for m in miss:
            print(f"      missing: {m}")
    if a.update_readme:
        colour = "brightgreen" if overall == 100 else "blue" if overall >= 50 else "orange"
        lines = [START, "",
                 f"![CanNet portfolio](https://img.shields.io/badge/CanNet_portfolio-{overall}%25-{colour})", "",
                 "| Project | Progress | Score |", "| --- | --- | --- |"]
        for p, s, _ in rows:
            lines.append(f"| [{p['id']} {p['title']}]({p['folder']}/) | `{bar(s)}` | {s}% |")
        lines += ["", f"_Scored by `tools/check_progress.py`; {overall}% overall._", END]
        readme = root / "README.md"
        text = readme.read_text()
        block = "\n".join(lines)
        text = re.sub(re.escape(START) + r".*?" + re.escape(END), block, text, flags=re.S) if START in text else text + "\n" + block + "\n"
        readme.write_text(text)
        print("\nREADME.md progress table updated")
    return 1 if a.strict and overall < 100 else 0


if __name__ == "__main__":
    sys.exit(main())
