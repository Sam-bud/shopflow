from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def order_item(quantity=2):
    return {"item_id": "ITEM_SHIRT", "service_id": "WASH", "quantity": quantity}


def test_quote_calculates_total():
    response = client.post(
        "/orders/quote",
        json={"business_id": "YK_LAUNDRY", "branch_id": "BRANCH_1", "items": [order_item()]},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 10.0
    assert response.json()["currency"] == "AED"


def test_quote_rejects_unknown_business():
    response = client.post(
        "/orders/quote",
        json={"business_id": "UNKNOWN", "branch_id": "BRANCH_1", "items": [order_item()]},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Business not found"


def test_confirm_rejects_changed_branch():
    response = client.post(
        "/orders/confirm",
        json={
            "business_id": "YK_LAUNDRY", "branch_id": "BRANCH_2",
            "quoted_branch_id": "BRANCH_1", "confirmed_total": 10,
            "items": [order_item()],
        },
    )

    assert response.status_code == 200
    assert response.json()["reason"] == "BRANCH_CHANGED"


def test_confirm_rejects_changed_price():
    response = client.post(
        "/orders/confirm",
        json={
            "business_id": "YK_LAUNDRY", "branch_id": "BRANCH_1",
            "quoted_branch_id": "BRANCH_1", "confirmed_total": 999,
            "items": [order_item()],
        },
    )

    assert response.status_code == 200
    assert response.json()["reason"] == "PRICE_CHANGED"
    assert response.json()["new_total"] == 10.0


def test_confirm_builds_whatsapp_payload():
    response = client.post(
        "/orders/confirm",
        json={
            "business_id": "YK_LAUNDRY", "branch_id": "BRANCH_1",
            "quoted_branch_id": "BRANCH_1", "confirmed_total": 10,
            "items": [order_item()],
        },
    )

    body = response.json()
    assert response.status_code == 200
    assert body["confirmed"] is True
    assert body["whatsapp_number"] == "917036011086"
    assert body["whatsapp_url"].startswith("https://wa.me/917036011086?text=")
