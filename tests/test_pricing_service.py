import pytest
from fastapi import HTTPException

from backend.app.services.pricing import calculate_items


def test_calculate_items_returns_line_items_and_total(catalog, shirt_wash_item):
    quote_items, total = calculate_items(catalog, [shirt_wash_item])

    assert total == 10.0
    assert quote_items[0]["item_name"] == "Shirt"
    assert quote_items[0]["line_total"] == 10


def test_calculate_items_supports_multiple_items(catalog):
    from backend.app.models.order import OrderItemRequest

    items = [
        OrderItemRequest(item_id="ITEM_SHIRT", service_id="WASH", quantity=2),
        OrderItemRequest(item_id="ITEM_BLANKET", service_id="WASH", quantity=1),
    ]

    quote_items, total = calculate_items(catalog, items)

    assert len(quote_items) == 2
    assert total == 35.0


def test_calculate_items_rejects_unknown_item(catalog, shirt_wash_item):
    shirt_wash_item.item_id = "ITEM_UNKNOWN"

    with pytest.raises(HTTPException) as error:
        calculate_items(catalog, [shirt_wash_item])

    assert error.value.status_code == 404
    assert error.value.detail == "Item not found: ITEM_UNKNOWN"


def test_calculate_items_rejects_unknown_service(catalog, shirt_wash_item):
    shirt_wash_item.service_id = "SERVICE_UNKNOWN"

    with pytest.raises(HTTPException) as error:
        calculate_items(catalog, [shirt_wash_item])

    assert error.value.status_code == 404
    assert error.value.detail == "Service not found: SERVICE_UNKNOWN"
