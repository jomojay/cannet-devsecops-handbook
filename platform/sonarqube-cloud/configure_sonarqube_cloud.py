#!/usr/bin/env python3
"""Configure SonarQube Cloud (formerly SonarCloud) for CanNet as code (handbook chapter 07.2).

Idempotent: safe to run on every change from the platform pipeline. It
  1. creates the "CanNet Gate" quality gate with the bank's conditions and makes it the default,
  2. creates (or confirms) each project listed in projects.json, private,
  3. sets each project's new code definition to "previous version",
  4. switches off Automatic Analysis so only CI analysis (with coverage and the gate) runs,
  5. assigns the gate to every project and prints a summary to keep as evidence.

Usage:
  export SONAR_TOKEN=...   # token of a user with Administer Quality Gates + Administer org
  python configure_sonarqube_cloud.py --org cannet-bank --projects projects.json [--dry-run]

projects.json: [{"key": "cannet-bank_cardhub-api", "name": "P2 CardHub API", "tier": "T0"}, ...]
"""
import argparse, json, os, sys
import requests

BASE = os.environ.get("SONAR_HOST_URL", "https://sonarcloud.io")
GATE = "CanNet Gate"
# metric, operator, threshold. Ratings: 1=A ... 5=E, so "GT 1" means "worse than A".
CONDITIONS = [
    ("new_security_rating", "GT", "1"),            # no new vulnerabilities
    ("new_reliability_rating", "GT", "1"),         # no new bugs
    ("new_security_hotspots_reviewed", "LT", "100"),
    ("new_coverage", "LT", "80"),
    ("new_duplicated_lines_density", "GT", "3"),
    ("new_blocker_violations", "GT", "0"),
    ("new_critical_violations", "GT", "0"),
]


class Sonar:
    def __init__(self, org, dry):
        self.org, self.dry = org, dry
        self.s = requests.Session()
        self.s.auth = (os.environ["SONAR_TOKEN"], "")

    def get(self, path, **p):
        p.setdefault("organization", self.org)
        r = self.s.get(f"{BASE}/api/{path}", params=p, timeout=30)
        r.raise_for_status()
        return r.json()

    def post(self, path, ok=(200, 204), **p):
        p.setdefault("organization", self.org)
        if self.dry:
            print(f"DRY POST {path} {p}")
            return {}
        r = self.s.post(f"{BASE}/api/{path}", data=p, timeout=30)
        if r.status_code not in ok:
            raise RuntimeError(f"{path}: {r.status_code} {r.text[:300]}")
        return r.json() if r.text else {}


def ensure_gate(sn):
    gates = {g["name"]: g for g in sn.get("qualitygates/list").get("qualitygates", [])}
    if GATE not in gates:
        sn.post("qualitygates/create", name=GATE)
        print(f"created gate {GATE}")
    existing = set()
    if GATE in gates and not sn.dry:
        shown = sn.get("qualitygates/show", name=GATE)
        existing = {(c["metric"], c["op"], c["error"]) for c in shown.get("conditions", [])}
    for metric, op, error in CONDITIONS:
        if (metric, op, error) not in existing:
            sn.post("qualitygates/create_condition", gateName=GATE, metric=metric, op=op, error=error)
            print(f"  condition {metric} {op} {error}")
    sn.post("qualitygates/set_as_default", name=GATE)


def ensure_project(sn, p):
    found = sn.get("projects/search", projects=p["key"]).get("components", [])
    if not found:
        sn.post("projects/create", project=p["key"], name=p["name"], visibility="private")
        print(f"created project {p['key']}")
    sn.post("new_code_periods/set", project=p["key"], type="PREVIOUS_VERSION")
    # Automatic Analysis cannot import coverage or fail a pipeline; CI analysis is mandatory.
    sn.post("autoscan/activation", ok=(200, 204, 400, 404), projectKey=p["key"], enable="false")
    sn.post("qualitygates/select", projectKey=p["key"], gateName=GATE)
    sn.post("project_tags/set", project=p["key"], tags=f"tier-{p.get('tier','t2').lower()}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", required=True)
    ap.add_argument("--projects", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    sn = Sonar(a.org, a.dry_run)
    ensure_gate(sn)
    projects = json.load(open(a.projects))
    for p in projects:
        ensure_project(sn, p)
    if not a.dry_run:
        for p in projects:
            g = sn.get("qualitygates/get_by_project", project=p["key"])["qualityGate"]["name"]
            print(f"{p['key']:40} gate={g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
