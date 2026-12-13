#!/usr/bin/env python3
"""Apply hierarchy.yaml to DefectDojo: SLA configurations, product types, products, standing
engagements, and the system settings CanNet relies on. Idempotent (handbook chapter 12.1).

Usage:
  DOJO_URL=https://defectdojo.internal.cannet.example DOJO_API_KEY=... \
  python bootstrap_defectdojo.py hierarchy.yaml [--dry-run]
"""
import argparse, datetime, os, sys
import requests, yaml

CRIT = {"very high": "very high", "high": "high", "medium": "medium", "low": "low"}


class Dojo:
    def __init__(self, dry):
        self.base = os.environ["DOJO_URL"].rstrip("/") + "/api/v2"
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Token {os.environ['DOJO_API_KEY']}"
        self.dry = dry

    def find(self, path, **q):
        r = self.s.get(f"{self.base}/{path}/", params={**q, "limit": 1000}, timeout=30)
        r.raise_for_status()
        return r.json()["results"]

    def upsert(self, path, match, body):
        found = [x for x in self.find(path, **match) if all(str(x.get(k)) == str(v) for k, v in match.items())]
        if self.dry:
            print(f"DRY {'PATCH' if found else 'POST'} {path} {body}")
            return found[0] if found else {"id": 0}
        if found:
            r = self.s.patch(f"{self.base}/{path}/{found[0]['id']}/", json=body, timeout=30)
        else:
            r = self.s.post(f"{self.base}/{path}/", json=body, timeout=30)
        if r.status_code >= 300:
            raise RuntimeError(f"{path} {body.get('name')}: {r.status_code} {r.text[:300]}")
        return r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config))
    d = Dojo(a.dry_run)

    # System settings: deduplication on, never delete duplicates (audit trail), SLA notifications on
    if not a.dry_run:
        d.s.patch(f"{d.base}/system_settings/1/", json={
            "enable_deduplication": True, "delete_duplicates": False,
            "enable_finding_sla": True, "enable_notify_sla_breach": True,
            "enable_notify_sla_exponential_backoff": True,
            "false_positive_history": True, "retroactive_false_positive_history": True,
        }, timeout=30).raise_for_status()

    sla = {}
    for c in cfg["sla_configurations"]:
        body = {k: c[k] for k in ("name", "description", "critical", "high", "medium", "low")}
        sla[c["name"]] = d.upsert("sla_configurations", {"name": c["name"]}, body)["id"]
    types = {}
    for t in cfg["product_types"]:
        types[t["name"]] = d.upsert("product_types", {"name": t["name"]},
                                    {"name": t["name"], "critical_product": t["critical_product"]})["id"]
    today = datetime.date.today()
    for p in cfg["products"]:
        body = {"name": p["name"], "description": p["description"], "prod_type": types[p["type"]],
                "sla_configuration": sla[p["sla"]], "business_criticality": CRIT[p["criticality"]],
                "internet_accessible": p["exposure"] == "internet-facing",
                "tags": [p["tier"].lower(), p["exposure"], f"team:{p['owner_team']}"],
                "enable_simple_risk_acceptance": False, "enable_full_risk_acceptance": True}
        prod = d.upsert("products", {"name": p["name"]}, body)
        for e in cfg["engagements"]:
            d.upsert("engagements", {"name": e["name"], "product": prod["id"]},
                     {"name": e["name"], "product": prod["id"], "engagement_type": e["engagement_type"],
                      "target_start": str(today), "target_end": str(today.replace(year=today.year + 3)),
                      "status": "In Progress", "deduplication_on_engagement": e["deduplication_on_engagement"]})
        print(f"product {p['name']}: SLA {p['sla']}, {len(cfg['engagements'])} standing engagements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
