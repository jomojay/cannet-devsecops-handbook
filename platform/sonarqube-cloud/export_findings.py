#!/usr/bin/env python3
"""Export SonarQube Cloud vulnerabilities and security hotspots for DefectDojo (chapter 12.1).

DefectDojo removed its "SonarQube API Import" pull connector in 3.5.0 (November 2026), so CanNet
pushes instead: this script calls the SonarQube Cloud Web API and writes two JSON files in the
shape DefectDojo's "SonarQube Scan" parser accepts (REST API JSON output). The pipeline then
re-imports both with platform/defectdojo/... or scripts/defectdojo/import_scan.py.

Usage:
  SONAR_TOKEN=... python export_findings.py --org cannet-bank --project cannet-bank_cardhub-api \
      --branch main --out sonar
  -> sonar-issues.json, sonar-hotspots.json
"""
import argparse, json, os
import requests

BASE = os.environ.get("SONAR_HOST_URL", "https://sonarcloud.io")


def paged(s, path, key, **params):
    page, items = 1, []
    while True:
        r = s.get(f"{BASE}/api/{path}", params={**params, "p": page, "ps": 500}, timeout=60)
        r.raise_for_status()
        data = r.json()
        items += data.get(key, [])
        total = data.get("paging", {}).get("total", data.get("total", 0))
        if page * 500 >= total or page >= 20:   # the API returns at most 10,000 results
            return data, items
        page += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--branch", default="main")
    ap.add_argument("--out", default="sonar")
    a = ap.parse_args()
    s = requests.Session()
    s.auth = (os.environ["SONAR_TOKEN"], "")
    base_params = {"organization": a.org, "branch": a.branch}
    meta, issues = paged(s, "issues/search", "issues", componentKeys=a.project, types="VULNERABILITY,BUG", resolved="false",
                         additionalFields="_all", **base_params)
    meta["issues"], meta["paging"] = issues, {"pageIndex": 1, "pageSize": len(issues), "total": len(issues)}
    json.dump(meta, open(f"{a.out}-issues.json", "w"))
    hmeta, hotspots = paged(s, "hotspots/search", "hotspots", projectKey=a.project, status="TO_REVIEW", **base_params)
    hmeta["hotspots"], hmeta["paging"] = hotspots, {"pageIndex": 1, "pageSize": len(hotspots), "total": len(hotspots)}
    json.dump(hmeta, open(f"{a.out}-hotspots.json", "w"))
    print(f"{len(issues)} issues, {len(hotspots)} hotspots to review")


if __name__ == "__main__":
    main()
