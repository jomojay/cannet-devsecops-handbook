import os, sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import cards, statements  # noqa: E402


def test_idor_vulnerable_leaks_other_customers_card():
    # Customer A asks for customer B's card and gets the full PAN: this is the bug
    leaked = cards.get_card_vulnerable("c-200", caller_customer_id="cust-A")
    assert leaked["pan"] == "5061460000000002"


def test_idor_fixed_blocks_other_customers_card():
    with pytest.raises(LookupError):
        cards.get_card_fixed("c-200", caller_customer_id="cust-A")


def test_idor_fixed_masks_own_card():
    own = cards.get_card_fixed("c-100", caller_customer_id="cust-A")
    assert own["pan"] == "539983******0001"


PAYLOAD = "x' OR '1'='1' --"


def test_sqli_vulnerable_returns_other_accounts():
    db = statements.make_db()
    rows = statements.search_vulnerable(db, "0011223344", PAYLOAD)
    assert any(r[0] == 3 for r in rows), "injection should expose account 0099887766"


def test_sqli_fixed_treats_payload_as_text():
    db = statements.make_db()
    assert statements.search_fixed(db, "0011223344", PAYLOAD) == []
    assert len(statements.search_fixed(db, "0011223344", "Transfer")) == 1
