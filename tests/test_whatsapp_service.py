from backend.app.services.whatsapp import build_whatsapp_message, build_whatsapp_url


def test_build_whatsapp_message_includes_order_details():
    items = [{"quantity": 2, "item_name": "Shirt", "service_name": "Wash", "line_total": 10}]

    message = build_whatsapp_message("YK Laundry", "AL Barsha", items, 10, "AED")

    assert "YK Laundry" in message
    assert "2 x Shirt - Wash = AED 10" in message
    assert "Total: AED 10" in message


def test_build_whatsapp_url_encodes_message():
    url = build_whatsapp_url("971500000000", "Total: AED 10")

    assert url == "https://wa.me/971500000000?text=Total%3A%20AED%2010"
