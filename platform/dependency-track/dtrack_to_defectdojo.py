#!/usr/bin/env python3
"""Nightly sync: Dependency-Track findings -> DefectDojo (chapter 12.1, ingestion model C).

For every active Dependency-Track project whose version is tagged "production", download the
Finding Packaging Format (FPF) export and re-import it into the matching DefectDojo product, in the
engagement "DependencyTrack (production)". Re-import keeps one living test per project: new CVEs
published against code already in production open findings, fixed ones close.

Mapping: Dependency-Track project name -> DefectDojo product name through product_map.json,
e.g. {"cardhub-api": "P2 CardHub", "mobile-bff": "P1 CanNet Mobile"}.

Usage (scheduled pipeline, 02:00 daily):
  DTRACK_URL=... DTRACK_API_KEY=... DOJO_URL=... DOJO_API_KEY=... \
  python dtrack_to_defectdojo.py --map product_map.json
"""
import argparse, io, json, os, sys
import requests

SCAN_TYPE = "Dependency Track Finding Packaging Format (FPF) Export"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True)
    ap.add_argument("--tag", default="production")
    a = ap.parse_args()
    pmap = json.load(open(a.map))
    dt = requests.Session(); dt.headers["X-Api-Key"] = os.environ["DTRACK_API_KEY"]
    dd = requests.Session(); dd.headers["Authorization"] = f"Token {os.environ['DOJO_API_KEY']}"
    dt_base = os.environ["DTRACK_URL"].rstrip("/") + "/api/v1"
    dd_base = os.environ["DOJO_URL"].rstrip("/") + "/api/v2"

    projects, page = [], 1
    while True:
        r = dt.get(f"{dt_base}/project/tag/{a.tag}", params={"pageNumber": page, "pageSize": 100}, timeout=60)
        r.raise_for_status()
        batch = r.json()
        projects += batch
        if len(batch) < 100:
            break
        page += 1

    failures = 0
    for p in projects:
        product = pmap.get(p["name"])
        if not product or p.get("active") is False:
            print(f"skip {p['name']} {p.get('version')}: not mapped or inactive")
            continue
        fpf = dt.get(f"{dt_base}/finding/project/{p['uuid']}/export", timeout=120)
        fpf.raise_for_status()
        data = {"scan_type": SCAN_TYPE, "product_name": product, "engagement_name": "DependencyTrack (production)",
                "test_title": f"Dependency-Track {p['name']}", "auto_create_context": "true",
                "close_old_findings": "true", "deduplication_on_engagement": "true",
                "version": p.get("version") or "", "tags": "dependency-track", "minimum_severity": "Low"}
        r = dd.post(f"{dd_base}/reimport-scan/", data=data,
                    files={"file": (f"{p['name']}.fpf.json", io.BytesIO(fpf.content))}, timeout=300)
        if r.status_code >= 300:
            failures += 1
            print(f"error {p['name']}: {r.status_code} {r.text[:300]}", file=sys.stderr)
        else:
            print(f"ok {p['name']} {p.get('version')} -> {product}: {r.json().get('statistics', {}).get('delta', {})}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
