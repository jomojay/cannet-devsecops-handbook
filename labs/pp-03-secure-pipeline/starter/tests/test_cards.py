from fastapi.testclient import TestClient

from app.main import CARDS, app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_owner_can_read_card():
    r = client.get("/cards/c-1001", headers={"X-Customer-Id": "cust-1"})
    assert r.status_code == 200
    assert r.json()["last4"] == "4417"


def test_other_customer_gets_404_not_403():
    # Broken object level authorisation test: cust-2 must not see cust-1's card
    r = client.get("/cards/c-1001", headers={"X-Customer-Id": "cust-2"})
    assert r.status_code == 404


def test_missing_header_is_rejected():
    assert client.get("/cards/c-1001").status_code == 422


def test_owner_can_freeze_card():
    r = client.post("/cards/c-1002/freeze", headers={"X-Customer-Id": "cust-2"})
    assert r.status_code == 200
    assert CARDS["c-1002"]["status"] == "frozen"
