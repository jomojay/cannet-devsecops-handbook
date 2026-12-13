"""A01 Broken Access Control: card lookup (handbook chapter 06, CardHub)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Card:
    card_id: str
    customer_id: str
    pan: str

    @property
    def masked(self) -> str:
        return f"{self.pan[:6]}******{self.pan[-4:]}"


CARDS = {
    "c-100": Card("c-100", "cust-A", "5399830000000001"),
    "c-200": Card("c-200", "cust-B", "5061460000000002"),
}


def get_card_vulnerable(card_id: str, caller_customer_id: str) -> dict:
    # VULNERABLE: trusts the ID from the request and ignores who is asking
    card = CARDS[card_id]
    return {"card_id": card.card_id, "pan": card.pan}


def get_card_fixed(card_id: str, caller_customer_id: str) -> dict:
    # FIXED: scoped to the caller; "not yours" looks exactly like "not found"; PAN masked
    card = CARDS.get(card_id)
    if card is None or card.customer_id != caller_customer_id:
        raise LookupError("Card not found")
    return {"card_id": card.card_id, "pan": card.masked}
