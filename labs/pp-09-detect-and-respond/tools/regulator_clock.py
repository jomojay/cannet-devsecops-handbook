#!/usr/bin/env python3
"""PP-09: work out the regulator notification deadlines from the moment CanNet became aware.

CanNet answers to several regulators at once (chapter 14). This computes each clock from one timestamp
so the incident lead can see, at a glance, which deadline bites first.

Usage:
  python tools/regulator_clock.py --aware "2026-03-14T02:10Z" [--classified "2026-03-14T03:00Z"] [--profile nigeria] [--json]
If --classified is omitted, DORA's 4-hour clock is shown from --aware with a note.
"""
import argparse
import datetime as dt
import json
import sys

# (name, who files, hours, counted from: "aware" or "classified", note)
PROFILES = {}
PROFILES["global"] = [
    ("DORA initial notification", "CISO", 4, "classified",
     "within 4h of classifying as major, and no later than 24h from aware"),
    ("DORA (hard limit from aware)", "CISO", 24, "aware", "latest initial notification"),
    ("GDPR / UK ICO", "DPO", 72, "aware", "personal data breach likely to risk individuals"),
    ("NYDFS Part 500 (CanNet Payments Inc.)", "US CISO", 72, "aware", "cybersecurity incident determined"),
    ("CBN (Nigeria market)", "Regional compliance", 24, "aware", "regional profile, chapter 02"),
    ("DORA intermediate report", "CISO", 72, "classified", "intermediate report"),
]
# Nigeria internal edition (chapter 14 of that edition): CanNet Bank Plc in Lagos, CanNet Remit Europe on AWS.
PROFILES["nigeria"] = [
    ("CBN (cyber incident report)", "CISO", 24, "aware", "within 24 hours of detection, framework template"),
    ("Card schemes and processor", "Head of Cards", 24, "aware", "suspected card data compromise; treat as same-day"),
    ("NDPC (NDPA personal data breach)", "DPO", 72, "aware", "breach likely to risk individuals' rights"),
    ("GDPR (CanNet Remit Europe, EU customers)", "EU DPO", 72, "aware", "personal data breach of EU customers"),
]


def parse(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--aware", required=True, help="when the bank became aware, ISO 8601, e.g. 2026-03-14T02:10Z")
    a.add_argument("--classified", help="when classified as major; defaults to --aware")
    a.add_argument("--profile", choices=sorted(PROFILES), default="global",
                   help="which regulators: global (EU, UK, US, Nigeria market) or nigeria (CBN, NDPC, card schemes, EU subsidiary)")
    a.add_argument("--json", action="store_true")
    o = a.parse_args()
    aware = parse(o.aware)
    classified = parse(o.classified) if o.classified else aware
    base = {"aware": aware, "classified": classified}

    rows = []
    for name, who, hours, frm, note in PROFILES[o.profile]:
        due = base[frm] + dt.timedelta(hours=hours)
        rows.append({"deadline": name, "owner": who, "due_utc": due.strftime("%Y-%m-%dT%H:%MZ"),
                     "hours": hours, "from": frm, "note": note, "_due": due})
    rows.sort(key=lambda r: r["_due"])

    if o.json:
        print(json.dumps([{k: v for k, v in r.items() if k != "_due"} for r in rows], indent=2))
        return 0

    uses_class = any(f == "classified" for _, _, _, f, _ in PROFILES[o.profile])
    print(f"Profile: {o.profile}   Aware: {aware:%Y-%m-%d %H:%M}Z" + (f"   Classified major: {classified:%Y-%m-%d %H:%M}Z" if uses_class else "") + "\n")
    print(f"{'Deadline':<42}{'Owner':<22}{'Due (UTC)':<20}From")
    print("-" * 104)
    first = rows[0]
    for r in rows:
        mark = "  <= first" if r is first else ""
        print(f"{r['deadline']:<42}{r['owner']:<22}{r['due_utc']:<20}{r['from']}{mark}")
    print(f"\nFirst deadline: {first['deadline']} at {first['due_utc']} ({first['owner']}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
