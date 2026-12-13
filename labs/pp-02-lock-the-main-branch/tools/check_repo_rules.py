#!/usr/bin/env python3
"""PP-02 evidence: which rules are really in effect on a branch, whatever set them?

Asks GitHub GET /repos/{repo}/rules/branches/{branch}, compares the answer with the CanNet baseline
and writes a CSV you can hand to an auditor. Exit code 1 when anything required is missing.

Usage: GH_TOKEN=$(gh auth token) python tools/check_repo_rules.py --repo you/cardhub-api \
           [--branch main] [--min-approvals 1] [--checks 'a,b'] [--csv evidence/branch-protection-evidence.csv]
"""
import argparse, csv, datetime, json, os, sys, urllib.request

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
REQUIRED = ["deletion", "non_fast_forward", "pull_request", "required_status_checks"]
REQUIRED_CHECKS = ["secrets (gitleaks)", "sast (SonarQube Cloud) and tests", "sca (Trivy) and SBOM (Syft)", "iac (Checkov)"]


def get(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json",
                                                      "X-GitHub-Api-Version": "2022-11-28"})
    if os.environ.get("GH_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--repo", required=True)
    a.add_argument("--branch", default="main")
    a.add_argument("--min-approvals", type=int, default=1)
    a.add_argument("--csv", default="evidence/branch-protection-evidence.csv")
    a.add_argument("--checks", default=",".join(REQUIRED_CHECKS),
                   help="comma-separated check names that must be required (default: the four PP-03 gates)")
    o = a.parse_args()

    rules = get(f"/repos/{o.repo}/rules/branches/{o.branch}")
    by_type = {}
    for r in rules:
        by_type.setdefault(r["type"], []).append(r)
    rows, failed = [], 0
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def add(control, ok, detail):
        nonlocal failed
        failed += 0 if ok else 1
        rows.append([now, o.repo, o.branch, control, "PASS" if ok else "FAIL", detail])

    for t in REQUIRED:
        src = ", ".join(sorted({f'{r.get("ruleset_source_type", "?")}:{r.get("ruleset_id", "?")}' for r in by_type.get(t, [])}))
        add(t, t in by_type, f"from {src}" if src else "rule not in effect")
    pr = [r.get("parameters", {}) for r in by_type.get("pull_request", [])]
    approvals = max([p.get("required_approving_review_count", 0) for p in pr] or [0])
    add("min_approvals", approvals >= o.min_approvals, f"{approvals} required (baseline {o.min_approvals})")
    have = {c["context"] for r in by_type.get("required_status_checks", [])
            for c in r.get("parameters", {}).get("required_status_checks", [])}
    for c in [x.strip() for x in o.checks.split(",") if x.strip()]:
        add(f"check: {c}", c in have, "required" if c in have else "not required")

    os.makedirs(os.path.dirname(o.csv) or ".", exist_ok=True)
    with open(o.csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["checked_at", "repository", "branch", "control", "result", "detail"])
        w.writerows(rows)
    for r in rows:
        print(f"{r[4]:4}  {r[3]:40} {r[5]}")
    print(f"RESULT: {len(rows) - failed}/{len(rows)} controls in effect; evidence written to {o.csv}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
