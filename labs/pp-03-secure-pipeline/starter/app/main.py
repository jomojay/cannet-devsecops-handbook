"""CardHub API (lab version): just enough of a card service to secure.

Endpoints
  GET  /health                     liveness
  GET  /cards/{card_id}            card details, only for the card's owner
  POST /cards/{card_id}/freeze     freeze a card, only for the card's owner

Authentication is simulated with an `X-Customer-Id` header so the lab needs no identity provider.
In CanNet's real service the customer ID comes from a validated access token (handbook chapter 06).
"""
from fastapi import FastAPI, Header, HTTPException

app = FastAPI(title="CardHub API (lab)")

# In-memory data; card numbers are never stored in clear, only the last four digits.
CARDS = {
    "c-1001": {"owner": "cust-1", "last4": "4417", "status": "active", "currency": "EUR"},
    "c-1002": {"owner": "cust-2", "last4": "9921", "status": "active", "currency": "USD"},
}


def _owned_card(card_id: str, customer_id: str) -> dict:
    card = CARDS.get(card_id)
    # Same 404 for "missing" and "not yours", so attackers cannot discover valid card IDs.
    if card is None or card["owner"] != customer_id:
        raise HTTPException(status_code=404, detail="card not found")
    return card


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/cards/{card_id}")
def get_card(card_id: str, x_customer_id: str = Header(...)) -> dict:
    card = _owned_card(card_id, x_customer_id)
    return {"id": card_id, "last4": card["last4"], "status": card["status"], "currency": card["currency"]}


@app.post("/cards/{card_id}/freeze")
def freeze_card(card_id: str, x_customer_id: str = Header(...)) -> dict:
    card = _owned_card(card_id, x_customer_id)
    card["status"] = "frozen"
    return {"id": card_id, "status": "frozen"}
