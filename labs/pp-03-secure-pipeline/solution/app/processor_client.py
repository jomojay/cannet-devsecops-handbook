"""Client for the card processor's sandbox API (fixed version: PP-03 step 8)."""
import os

import httpx
import yaml


def _api_key() -> str:
    # FIX 1: the key comes from the environment. In Azure it is injected from Key Vault through a
    # managed identity (chapter 09); locally you export it in your shell. It is never in Git.
    key = os.environ.get("PROCESSOR_API_KEY")
    if not key:
        raise RuntimeError("PROCESSOR_API_KEY is not set")
    return key


def get_settlement_report(day: str) -> dict:
    # FIX 2: certificate verification stays on (httpx verifies by default; never pass verify=False).
    r = httpx.get(
        f"https://processor-sandbox.example/settlements/{day}",
        headers={"Authorization": f"Bearer {_api_key()}"},
        timeout=10.0,
    )
    r.raise_for_status()
    # FIX 3: safe_load only builds plain data (dicts, lists, strings, numbers).
    return yaml.safe_load(r.text)
