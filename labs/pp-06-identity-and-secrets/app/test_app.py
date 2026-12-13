"""Offline tests for the PP-06 app: no Azure needed. A fake client stands in for Key Vault."""
import app as appmod


class FakeSecret:
    value = "Zr8Lq2Vx9TnW4pKc-ROTATED-9f3a"


class FakeClient:
    def __init__(self, vault_url, credential):
        assert vault_url.startswith("https://")
        self.credential = credential

    def get_secret(self, name):
        assert name == "processor-api-key"
        return FakeSecret()


def test_mask_hides_value():
    assert appmod.mask("abcdefgh1234") == {"length": 12, "last4": "1234"}


def test_unresolved_reference_is_reported_as_none():
    assert appmod.mask("@Microsoft.KeyVault(VaultName=x;SecretName=y)") is None


def test_sdk_read_uses_credential_not_a_stored_key():
    v = appmod.read_with_sdk("https://kv.vault.azure.net/", credential=object(), client_cls=FakeClient)
    assert v.endswith("9f3a")


def test_endpoint_never_returns_the_secret(monkeypatch):
    monkeypatch.setenv("PROCESSOR_API_KEY", FakeSecret.value)
    monkeypatch.setenv("KEY_VAULT_URL", "https://kv.vault.azure.net/")
    monkeypatch.setattr(appmod, "read_with_sdk", lambda url: FakeSecret.value)
    body = appmod.app.test_client().get("/secret-check").get_json()
    assert FakeSecret.value not in str(body)
    assert body["via_key_vault_reference"] == {"length": 29, "last4": "9f3a"}
    assert body["via_managed_identity_sdk"]["last4"] == "9f3a"
