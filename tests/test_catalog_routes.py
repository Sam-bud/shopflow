from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_get_catalog_returns_requested_branch():
    response = client.get("/businesses/YK_LAUNDRY/branches/BRANCH_1/catalog")

    assert response.status_code == 200
    body = response.json()
    assert body["business_id"] == "YK_LAUNDRY"
    assert body["branch"]["branch_id"] == "BRANCH_1"
    assert body["currency"] == "AED"


def test_get_catalog_rejects_unknown_branch():
    response = client.get("/businesses/YK_LAUNDRY/branches/UNKNOWN/catalog")

    assert response.status_code == 404
    assert response.json()["detail"] == "Branch not found"


def test_search_catalog_finds_item_alias():
    response = client.get(
        "/businesses/YK_LAUNDRY/branches/BRANCH_1/catalog/search",
        params={"q": "pant"},
    )

    assert response.status_code == 200
    assert response.json()["results"][0]["item_id"] == "ITEM_TROUSER"
