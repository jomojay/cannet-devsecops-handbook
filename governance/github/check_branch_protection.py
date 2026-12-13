#!/usr/bin/env python3
"""Evidence and drift check: does every repository's default branch carry the CanNet rules?

For each non-archived repository in the organisation it asks GitHub which rules are *in effect*
on the default branch (GET /repos/{owner}/{repo}/rules/branches/{branch}), whatever ruleset or
legacy branch protection they come from, and compares them with the required baseline.

Usage:
  GH_TOKEN=... python check_branch_protection.py --org cannet-bank --csv evidence.csv
Exit code 1 if any repository fails, so it can run nightly in a pipeline and raise an alert.
Output CSV is the audit evidence for CNB-01 (chapter 07.1) and ISO 27001 8.32 / PCI DSS 6.5.
"""
import argparse, csv, os, sys
import requests

API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
REQUIRED = {"deletion", "non_fast_forward", "pull_request", "required_status_checks", "workflows", "required_signatures"}
MIN_APPROVALS = {"T0": 2, "default": 1}


def gh(session, path, **params):
    out, url = [], f"{API}{path}"
    while url:
        r = session.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        out.extend(data if isinstance(data, list) else [data])
        url, params = r.links.get("next", {}).get("url"), None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", required=True)
    ap.add_argument("--csv", default="branch-protection-evidence.csv")
    a = ap.parse_args()
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                      "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    tiers = {p["repository_name"]: {v["property_name"]: v["value"] for v in p["properties"]}.get("risk_tier", "default")
             for p in gh(s, f"/orgs/{a.org}/properties/values", per_page=100)}
    failures, rows = 0, []
    for repo in gh(s, f"/orgs/{a.org}/repos", per_page=100, type="all"):
        if repo["archived"]:
            continue
        branch = repo["default_branch"]
        rules = gh(s, f"/repos/{a.org}/{repo['name']}/rules/branches/{branch}", per_page=100)
        types = {r["type"] for r in rules}
        approvals = max([r["parameters"]["required_approving_review_count"] for r in rules if r["type"] == "pull_request"] or [0])
        code_owner = any(r["type"] == "pull_request" and r["parameters"].get("require_code_owner_review") for r in rules)
        tier = tiers.get(repo["name"], "default")
        missing = sorted(REQUIRED - types)
        problems = missing + ([f"approvals<{MIN_APPROVALS.get(tier, 1)}"] if approvals < MIN_APPROVALS.get(tier, 1) else []) \
            + ([] if code_owner else ["no_code_owner_review"])
        failures += bool(problems)
        rows.append([repo["name"], tier, branch, approvals, code_owner, ";".join(sorted(types)), ";".join(problems) or "PASS"])
    with open(a.csv, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["repository", "risk_tier", "branch", "approvals", "code_owner_review", "rules_in_effect", "result"])
        w.writerows(rows)
    print(f"{len(rows)} repositories checked, {failures} failing. Evidence: {a.csv}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
