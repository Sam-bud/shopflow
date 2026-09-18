from fastapi.testclient import TestClient

from backend.app.api import agent_routes
from backend.app.main import app


client = TestClient(app)


def test_agent_order_returns_clarification(monkeypatch):
    monkeypatch.setattr(
        agent_routes,
        "interpret_order",
        lambda *args: {"status": "NEEDS_CLARIFICATION", "message": "Which service?"},
    )

    response = client.post(
        "/agent/order",
        json={"business_id": "YK_LAUNDRY", "branch_id": "BRANCH_1", "text": "shirts"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "NEEDS_CLARIFICATION", "message": "Which service?", "user_text": "shirts"
    }


def test_agent_order_quotes_interpreted_items(monkeypatch):
    monkeypatch.setattr(
        agent_routes,
        "interpret_order",
        lambda *args: {
            "status": "COMPLETE",
            "items": [{"item_id": "ITEM_SHIRT", "service_id": "WASH", "quantity": 2}],
        },
    )

    response = client.post(
        "/agent/order",
        json={
            "business_id": "YK_LAUNDRY", "branch_id": "BRANCH_1", "text": "two shirts wash"
        },
    )

    body = response.json()
    assert response.status_code == 200
    assert body["total"] == 10.0
    assert body["quote_items"][0]["item_name"] == "Shirt"


def test_agent_order_rejects_unknown_business():
    response = client.post(
        "/agent/order",
        json={
            "business_id": "UNKNOWN", "branch_id": "BRANCH_1", "text": "two shirts wash"
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Business not found"
