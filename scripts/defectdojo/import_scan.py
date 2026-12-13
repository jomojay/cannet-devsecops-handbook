#!/usr/bin/env python3
"""Re-import scanner output into DefectDojo (handbook chapter 12).

Uses the DefectDojo v2 API `reimport-scan` endpoint with auto_create_context, so the
product, engagement and test are created on first run and updated on later runs.
Re-import (not import) is what keeps one living test per tool: findings that disappear
from a scan are closed automatically, new ones are added, and history is preserved.

Usage:
    export DOJO_URL=https://defectdojo.internal.cannet.example
    export DOJO_API_KEY=...            # an API v2 key for a CI service account
    python import_scan.py --product "P2 CardHub" --engagement "CI main" --build "$GIT_SHA" \
        --scan "Trivy Scan=trivy-fs.json" --scan "ZAP Scan=zap.xml"

Scan type names must match DefectDojo parser names exactly, for example:
    "Trivy Scan", "Gitleaks Scan", "Checkov Scan", "ZAP Scan", "Burp Scan",
    "CycloneDX Scan", "SARIF", "Dependency Track Finding Packaging Format (FPF) Export"
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import requests

TIMEOUT = 120


def reimport(session: requests.Session, base: str, scan_type: str, path: Path, args) -> dict:
    data = {
        "scan_type": scan_type,
        "product_name": args.product,
        "product_type_name": args.product_type,
        "engagement_name": args.engagement,
        "test_title": f"{scan_type} ({path.name})",
        "auto_create_context": "true",
        "deduplication_on_engagement": "true",
        "close_old_findings": "true",
        "minimum_severity": args.minimum_severity,
        "active": "true",
        "verified": "false",          # a human verifies during triage
        "build_id": args.build or "",
        "commit_hash": args.build or "",
        "branch_tag": args.branch or "",
        "tags": "ci",
    }
    with path.open("rb") as handle:
        resp = session.post(f"{base}/api/v2/reimport-scan/", data=data,
                            files={"file": (path.name, handle)}, timeout=TIMEOUT)
    if resp.status_code >= 300:
        raise RuntimeError(f"{scan_type} {path}: HTTP {resp.status_code} {resp.text[:500]}")
    return resp.json()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--product", required=True)
    parser.add_argument("--product-type", default="CanNet Applications")
    parser.add_argument("--engagement", required=True)
    parser.add_argument("--build")
    parser.add_argument("--branch", default=os.getenv("GITHUB_REF_NAME", ""))
    parser.add_argument("--minimum-severity", default="Info")
    parser.add_argument("--scan", action="append", required=True, metavar="TYPE=PATH")
    args = parser.parse_args()

    base = os.environ["DOJO_URL"].rstrip("/")
    session = requests.Session()
    session.headers["Authorization"] = f"Token {os.environ['DOJO_API_KEY']}"

    failures = 0
    for item in args.scan:
        scan_type, _, raw_path = item.partition("=")
        path = Path(raw_path)
        if not path.is_file():
            print(f"skip: {path} not found (stage may have been skipped)")
            continue
        try:
            result = reimport(session, base, scan_type, path, args)
            stats = result.get("statistics", {}).get("delta", {})
            print(f"ok: {scan_type} -> test {result.get('test')} delta={stats}")
        except Exception as exc:  # report every failure, then exit non-zero
            failures += 1
            print(f"error: {exc}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
