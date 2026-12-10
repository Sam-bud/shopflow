import json
from pathlib import Path


CONFIG_DIR = (
    Path(__file__).parent.parent.parent
    / "app"
    / "config"
)


def load_business_config(business_id):

    config_file = (
        CONFIG_DIR
        / f"{business_id}.json"
    )

    with open(
        config_file,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def validate_and_price_order_lines(
    order_lines,
    business_id
):

    business = load_business_config(
        business_id
    )

    currency = business["currency"]

    for order_line in order_lines:

        item_id = order_line.get("item_id")
        service_id = order_line.get("service_id")
        quantity = order_line.get("quantity")

        order_line["valid"] = False

        # ---------------------------------------
        # Find canonical item in business config
        # ---------------------------------------

        matched_item = None

        for category in business["categories"]:

            for item in category["items"]:

                if item["item_id"] == item_id:
                    matched_item = item
                    break

            if matched_item:
                break


        if matched_item is None:

            order_line["error"] = (
                f"Unknown item: {item_id}"
            )

            continue


        # ---------------------------------------
        # Find service valid for that item
        # ---------------------------------------

        matched_service = None

        for service in matched_item["services"]:

            if service["service_id"] == service_id:

                matched_service = service
                break


        if matched_service is None:

            order_line["error"] = (
                f"{service_id} is not available "
                f"for {matched_item['item_name']}"
            )

            continue


        # ---------------------------------------
        # Validate quantity
        # ---------------------------------------

        if quantity is None or quantity <= 0:

            order_line["error"] = (
                "Invalid quantity"
            )

            continue


        # ---------------------------------------
        # Config is source of truth
        # ---------------------------------------

        unit_price = matched_service["price"]

        order_line["item_name"] = (
            matched_item["item_name"]
        )

        order_line["service_name"] = (
            matched_service["service_name"]
        )

        order_line["unit_price"] = unit_price

        order_line["line_total"] = (
            unit_price * quantity
        )

        order_line["currency"] = currency

        order_line["valid"] = True


    return order_lines