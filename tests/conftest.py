import json
from pathlib import Path

import pytest

from backend.app.models.order import OrderItemRequest


@pytest.fixture
def catalog():
    path = Path(__file__).parents[1] / "backend" / "app" / "config" / "YK_LAUNDRY.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def shirt_wash_item():
    return OrderItemRequest(item_id="ITEM_SHIRT", service_id="WASH", quantity=2)
