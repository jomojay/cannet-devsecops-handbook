"""Tests for the regulator-clock calculator."""
import json
import subprocess
import sys

CMD = [sys.executable, "tools/regulator_clock.py", "--aware", "2026-03-14T02:10Z",
       "--classified", "2026-03-14T03:00Z", "--json"]


def rows():
    return json.loads(subprocess.check_output(CMD))


def test_dora_initial_is_four_hours_from_classification():
    d = next(r for r in rows() if r["deadline"] == "DORA initial notification")
    assert d["due_utc"] == "2026-03-14T07:00Z"
    assert d["owner"] == "CISO"


def test_gdpr_is_72_hours_from_aware():
    d = next(r for r in rows() if r["deadline"].startswith("GDPR"))
    assert d["due_utc"] == "2026-03-17T02:10Z"


def test_rows_sorted_earliest_first():
    due = [r["due_utc"] for r in rows()]
    assert due == sorted(due)


def test_dora_initial_is_the_first_deadline():
    assert rows()[0]["deadline"] == "DORA initial notification"


def test_nigeria_profile_cbn_first():
    out = json.loads(subprocess.check_output([sys.executable, "tools/regulator_clock.py", "--aware",
                                              "2026-03-14T02:10Z", "--profile", "nigeria", "--json"]))
    assert out[0]["deadline"].startswith("CBN") and out[0]["due_utc"] == "2026-03-15T02:10Z"
    assert any(r["deadline"].startswith("NDPC") and r["due_utc"] == "2026-03-17T02:10Z" for r in out)
