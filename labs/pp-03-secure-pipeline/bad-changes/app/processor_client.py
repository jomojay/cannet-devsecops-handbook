"""Client for the card processor's sandbox API (deliberately insecure lab code: PP-03 step 6)."""
import httpx
import yaml

# BAD 1: a credential written into source code. Anyone who can read the repository can use it.
processor_api_key = "Zr8Lq2Vx9TnW4pKc7Hs1Bm6Dy3Fj0GaE"


def get_settlement_report(day: str) -> dict:
    # BAD 2: TLS certificate verification switched off. A machine in the middle can read and change traffic.
    r = httpx.get(
        f"https://processor-sandbox.example/settlements/{day}",
        headers={"Authorization": f"Bearer {processor_api_key}"},
        verify=False,
    )
    # BAD 3: yaml.load with the full loader can build arbitrary Python objects from the response.
    return yaml.load(r.text, Loader=yaml.Loader)
