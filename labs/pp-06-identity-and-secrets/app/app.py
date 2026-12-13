"""PP-06 demo app: reads the processor API key from Key Vault with the app's managed identity.

Two ways, both without any stored credential:
  1. App Service resolves the Key Vault reference in the PROCESSOR_API_KEY setting at start-up.
  2. The code asks Key Vault directly with DefaultAzureCredential (the managed identity in Azure).
The response never contains the secret: only its length and last 4 characters, so you can prove
the read worked in a screenshot without leaking anything.
"""
import os

from flask import Flask, jsonify

app = Flask(__name__)
SECRET_NAME = "processor-api-key"


def mask(value):
    if not value or value.startswith("@Microsoft.KeyVault("):
        return None  # unresolved reference: App Service could not read the vault
    return {"length": len(value), "last4": value[-4:]}


def read_with_sdk(vault_url, credential=None, client_cls=None):
    if client_cls is None:
        from azure.keyvault.secrets import SecretClient as client_cls
    if credential is None:
        from azure.identity import DefaultAzureCredential
        credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)
    return client_cls(vault_url=vault_url, credential=credential).get_secret(SECRET_NAME).value


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/secret-check")
def secret_check():
    via_reference = mask(os.environ.get("PROCESSOR_API_KEY"))
    try:
        via_sdk = mask(read_with_sdk(os.environ["KEY_VAULT_URL"]))
        sdk_error = None
    except Exception as e:  # report the class only: messages can contain request details
        via_sdk, sdk_error = None, type(e).__name__
    return jsonify(
        secret=SECRET_NAME,
        via_key_vault_reference=via_reference,
        via_managed_identity_sdk=via_sdk,
        sdk_error=sdk_error,
        stored_credentials_in_app=0,
    )
