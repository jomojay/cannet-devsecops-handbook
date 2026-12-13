# Copy to tests/test_processor_client.py so the new module keeps coverage above 80%.
import httpx
import pytest

from app import processor_client


def test_missing_key_fails_closed(monkeypatch):
    monkeypatch.delenv("PROCESSOR_API_KEY", raising=False)
    with pytest.raises(RuntimeError):
        processor_client.get_settlement_report("2026-12-01")


def test_report_is_parsed_safely(monkeypatch):
    monkeypatch.setenv("PROCESSOR_API_KEY", "test-only")

    def fake_get(url, headers, timeout):
        assert headers["Authorization"] == "Bearer test-only"
        return httpx.Response(200, text="total: 12\ncurrency: EUR\n", request=httpx.Request("GET", url))

    monkeypatch.setattr(processor_client.httpx, "get", fake_get)
    assert processor_client.get_settlement_report("2026-12-01") == {"total": 12, "currency": "EUR"}


def test_unsafe_yaml_tag_is_rejected(monkeypatch):
    monkeypatch.setenv("PROCESSOR_API_KEY", "test-only")
    evil = "!!python/object/apply:os.system ['echo pwned']"
    monkeypatch.setattr(processor_client.httpx, "get",
                        lambda url, headers, timeout: httpx.Response(200, text=evil, request=httpx.Request("GET", url)))
    with pytest.raises(Exception):
        processor_client.get_settlement_report("2026-12-01")
