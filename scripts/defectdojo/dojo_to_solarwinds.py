#!/usr/bin/env python3
"""DefectDojo -> SolarWinds Service Desk bridge (handbook chapter 12).

DefectDojo is the single source of truth for findings. SolarWinds Service Desk (SWSD) is
where engineering teams receive and track work. This bridge keeps the two in step:

  1. OPEN:   every active, verified finding at or above the ticketing threshold that has no
             ticket yet gets an SWSD incident, assigned to the product's owning team, with
             a due date taken from the CanNet remediation SLA.
  2. LINK:   the incident number and URL are written back to the finding (tag + note), so
             auditors can trace finding -> ticket -> fix in both directions.
  3. CLOSE:  when DefectDojo marks a finding mitigated (retest passed or scanner no longer
             sees it), the linked incident is resolved automatically.
  4. GUARD:  when an engineer resolves an incident but the finding is still active, the
             incident is re-opened with a comment asking for a retest. Only the scanner or
             AppSec can close a finding; a ticket status alone never does.

Run every 15 minutes from a scheduled pipeline or an Azure Container Apps job.
Secrets come from environment variables populated from Key Vault, never from code.

Environment:
    DOJO_URL, DOJO_API_KEY
    SWSD_API_URL      default https://api.samanage.com (EU tenants: https://apieu.samanage.com)
    SWSD_TOKEN        SolarWinds Service Desk JSON Web Token for an integration user
    SWSD_PORTAL_URL   e.g. https://cannet.samanage.com (used to build links)
    TEAM_MAP          optional JSON file mapping DefectDojo product names to the SWSD group email
                      that should own the ticket (create the category "Information Security"
                      and subcategory "Vulnerability Remediation" in SWSD first)
    DRY_RUN=1         print what would happen without writing anything
"""
from __future__ import annotations

import json
import logging
import os
import sys
from datetime import date, datetime, timedelta, timezone

import requests

log = logging.getLogger("dojo-swsd")
TIMEOUT = 60
TICKET_TAG_PREFIX = "swsd-"
TICKET_THRESHOLD = {"Critical", "High", "Medium"}   # Low and Info stay in DefectDojo only

# CanNet remediation SLA in days, by severity and exposure (chapter 12)
SLA_DAYS = {
    ("Critical", "internet"): 3, ("Critical", "internal"): 7,
    ("High", "internet"): 15, ("High", "internal"): 30,
    ("Medium", "internet"): 60, ("Medium", "internal"): 90,
    ("Low", "internet"): 120, ("Low", "internal"): 180,
}
SWSD_PRIORITY = {"Critical": "Critical", "High": "High", "Medium": "Medium", "Low": "Low"}


class Dojo:
    def __init__(self, url: str, key: str):
        self.base = url.rstrip("/") + "/api/v2"
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Token {key}"

    def paged(self, path: str, params: dict):
        url, params = f"{self.base}{path}", {**params, "limit": 200}
        while url:
            r = self.s.get(url, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            body = r.json()
            yield from body["results"]
            url, params = body.get("next"), None

    def findings(self, **filters):
        return self.paged("/findings/", {"prefetch": "test__engagement__product", **filters})

    def add_tag_and_note(self, finding: dict, tag: str, note: str) -> None:
        tags = sorted(set(finding.get("tags", [])) | {tag})
        self.s.patch(f"{self.base}/findings/{finding['id']}/", json={"tags": tags},
                     timeout=TIMEOUT).raise_for_status()
        self.s.post(f"{self.base}/findings/{finding['id']}/notes/", json={"entry": note},
                    timeout=TIMEOUT).raise_for_status()


class ServiceDesk:
    def __init__(self, api_url: str, token: str, portal: str):
        self.base, self.portal = api_url.rstrip("/"), portal.rstrip("/")
        self.s = requests.Session()
        self.s.headers.update({
            "X-Samanage-Authorization": f"Bearer {token}",
            "Accept": "application/vnd.samanage.v2.1+json",
            "Content-Type": "application/json",
        })

    def create_incident(self, payload: dict) -> dict:
        r = self.s.post(f"{self.base}/incidents.json", json={"incident": payload}, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()

    def get_incident(self, incident_id: str) -> dict:
        r = self.s.get(f"{self.base}/incidents/{incident_id}.json", timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()

    def set_state(self, incident_id: str, state: str, comment: str) -> None:
        self.s.put(f"{self.base}/incidents/{incident_id}.json",
                   json={"incident": {"state": state}}, timeout=TIMEOUT).raise_for_status()
        self.s.post(f"{self.base}/incidents/{incident_id}/comments.json",
                    json={"comment": {"body": comment, "is_private": False}},
                    timeout=TIMEOUT).raise_for_status()

    def link(self, incident: dict) -> str:
        return f"{self.portal}/incidents/{incident['id']}"


def exposure_of(finding: dict) -> str:
    product = finding.get("test", {}).get("engagement", {}).get("product", {})
    tags = set(product.get("tags", [])) | set(finding.get("tags", []))
    return "internet" if "internet-facing" in tags else "internal"


def ticket_id(finding: dict) -> str | None:
    for tag in finding.get("tags", []):
        if tag.startswith(TICKET_TAG_PREFIX):
            return tag[len(TICKET_TAG_PREFIX):]
    return None


def due_date(finding: dict) -> str:
    days = SLA_DAYS[(finding["severity"], exposure_of(finding))]
    found = date.fromisoformat(finding["date"])
    return (found + timedelta(days=days)).isoformat()


def build_incident(finding: dict, team_map: dict, dojo_url: str) -> dict:
    product = finding["test"]["engagement"]["product"]["name"]
    link = f"{dojo_url.rstrip('/')}/finding/{finding['id']}"
    cwe = f"CWE-{finding['cwe']}" if finding.get("cwe") else "CWE not set"
    description = (
        f"<p><b>Security finding</b> from DefectDojo: <a href='{link}'>{link}</a></p>"
        f"<p>Product: {product}<br>Severity: {finding['severity']}<br>{cwe}<br>"
        f"Location: {finding.get('file_path') or finding.get('component_name') or 'see finding'}</p>"
        f"<p>{(finding.get('description') or '')[:3000]}</p>"
        f"<p><b>Fix guidance:</b> {(finding.get('mitigation') or 'See finding.')[:2000]}</p>"
        "<p>Resolve this ticket only after the fix is deployed. DefectDojo closes the finding "
        "after a successful retest, and that closes this ticket automatically.</p>"
    )
    return {
        "name": f"[{finding['severity']}] {product}: {finding['title']}"[:250],
        "description": description,
        "priority": SWSD_PRIORITY[finding["severity"]],
        "category": {"name": "Information Security"},
        "subcategory": {"name": "Vulnerability Remediation"},
        "assignee": {"email": team_map.get(product, "appsec-triage@cannet.example")},
        "due_at": due_date(finding),
        "tags": "security,defectdojo",
    }


def open_tickets(dojo: Dojo, swsd: ServiceDesk, team_map: dict, dry: bool) -> None:
    for f in dojo.findings(active="true", verified="true", duplicate="false",
                           risk_accepted="false", false_p="false"):
        if f["severity"] not in TICKET_THRESHOLD or ticket_id(f):
            continue
        payload = build_incident(f, team_map, os.environ["DOJO_URL"])
        if dry:
            log.info("DRY open: finding %s -> %s", f["id"], payload["name"])
            continue
        incident = swsd.create_incident(payload)
        dojo.add_tag_and_note(f, f"{TICKET_TAG_PREFIX}{incident['id']}",
                              f"SolarWinds Service Desk incident #{incident.get('number')}: {swsd.link(incident)}")
        log.info("opened incident %s for finding %s", incident.get("number"), f["id"])


def sync_states(dojo: Dojo, swsd: ServiceDesk, dry: bool) -> None:
    # Filtering by tag prefix happens here in Python so the script only relies on
    # DefectDojo filters that exist in every recent version.
    # Findings closed in DefectDojo -> resolve their tickets
    for f in dojo.findings(is_mitigated="true"):
        inc_id = ticket_id(f)
        if not inc_id:
            continue
        inc = swsd.get_incident(inc_id)
        if inc.get("state") not in ("Resolved", "Closed"):
            msg = f"Finding {f['id']} verified fixed in DefectDojo on {f.get('mitigated')}. Resolving."
            log.info("resolve %s", inc_id) if dry else swsd.set_state(inc_id, "Resolved", msg)

    # Tickets resolved by engineers while the finding is still active -> re-open
    for f in dojo.findings(active="true"):
        inc_id = ticket_id(f)
        if not inc_id:
            continue
        inc = swsd.get_incident(inc_id)
        if inc.get("state") in ("Resolved", "Closed"):
            msg = ("Re-opened automatically: the finding is still active in DefectDojo. "
                   "Request a retest from AppSec or wait for the next pipeline scan.")
            log.info("reopen %s", inc_id) if dry else swsd.set_state(inc_id, "Assigned", msg)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    dry = os.getenv("DRY_RUN") == "1"
    team_map = {}
    if os.getenv("TEAM_MAP"):
        with open(os.environ["TEAM_MAP"], encoding="utf-8") as fh:
            team_map = json.load(fh)
    dojo = Dojo(os.environ["DOJO_URL"], os.environ["DOJO_API_KEY"])
    swsd = ServiceDesk(os.getenv("SWSD_API_URL", "https://api.samanage.com"),
                       os.environ["SWSD_TOKEN"], os.environ["SWSD_PORTAL_URL"])
    started = datetime.now(timezone.utc)
    open_tickets(dojo, swsd, team_map, dry)
    sync_states(dojo, swsd, dry)
    log.info("run finished in %ss", (datetime.now(timezone.utc) - started).seconds)
    return 0


if __name__ == "__main__":
    sys.exit(main())
