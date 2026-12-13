#!/usr/bin/env python3
"""Create the least-privilege teams and API keys CanNet uses in Dependency-Track (chapter 08.1).

Run once after first login (and after rotating keys). Uses the REST API with an administrator's
API key. Prints each new key ONCE: store it straight into Key Vault (the script can do it for you
with --keyvault), because Dependency-Track keeps only a hash and cannot show it again.

Teams:
  ci-bom-upload     BOM_UPLOAD, PROJECT_CREATION_UPLOAD, VIEW_PORTFOLIO   -> pipelines
  defectdojo-sync   VIEW_PORTFOLIO, VIEW_VULNERABILITY, VIEW_POLICY_VIOLATION -> nightly FPF sync
  appsec-auditors   VIEW_PORTFOLIO, VIEW_VULNERABILITY, VULNERABILITY_ANALYSIS,
                    POLICY_VIOLATION_ANALYSIS                              -> people (SSO group)

Usage:
  DTRACK_URL=https://dtrack-api.internal.cannet.example DTRACK_ADMIN_KEY=odt_... \
  python bootstrap_dtrack.py [--keyvault kv-cannet-devsecops]
"""
import argparse, os, subprocess, sys
import requests

TEAMS = {
    "ci-bom-upload": ["BOM_UPLOAD", "PROJECT_CREATION_UPLOAD", "VIEW_PORTFOLIO"],
    "defectdojo-sync": ["VIEW_PORTFOLIO", "VIEW_VULNERABILITY", "VIEW_POLICY_VIOLATION"],
    "appsec-auditors": ["VIEW_PORTFOLIO", "VIEW_VULNERABILITY", "VULNERABILITY_ANALYSIS",
                        "POLICY_VIOLATION_ANALYSIS"],
}
KEYED = {"ci-bom-upload": "dtrack-ci-api-key", "defectdojo-sync": "dtrack-dojo-sync-api-key"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyvault")
    a = ap.parse_args()
    base = os.environ["DTRACK_URL"].rstrip("/") + "/api/v1"
    s = requests.Session()
    s.headers.update({"X-Api-Key": os.environ["DTRACK_ADMIN_KEY"], "Content-Type": "application/json"})
    existing = {t["name"]: t for t in s.get(f"{base}/team", timeout=30).json()}
    for name, perms in TEAMS.items():
        team = existing.get(name) or s.put(f"{base}/team", json={"name": name}, timeout=30).json()
        have = {p["name"] for p in team.get("permissions", [])}
        for perm in perms:
            if perm not in have:
                s.post(f"{base}/permission/{perm}/team/{team['uuid']}", timeout=30).raise_for_status()
        print(f"team {name}: {', '.join(perms)}")
        if name in KEYED and not team.get("apiKeys"):
            key = s.put(f"{base}/team/{team['uuid']}/key", timeout=30).json()["key"]
            if a.keyvault:
                subprocess.run(["az", "keyvault", "secret", "set", "--vault-name", a.keyvault,
                                "--name", KEYED[name], "--value", key, "-o", "none"], check=True)
                print(f"  key stored in {a.keyvault}/{KEYED[name]}")
            else:
                print(f"  NEW KEY (shown once): {key}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
