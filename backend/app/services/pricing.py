from fastapi import FastAPI, HTTPException

def calculate_items(data, request_items):
    quote_items=[]
    total=0.0

    for request_item in request_items:
        # Find item in catalog
        found_item = None

        for category in data["categories"]:
            for item in category["items"]:
                if item["item_id"] == request_item.item_id:
                    found_item = item
                    break

            if found_item:
                break

        if found_item is None:
            raise HTTPException(
                status_code=404,
                detail=f"Item not found: {request_item.item_id}"
            )

        # Find requested service for that item
        found_service = next(
            (
                service
                for service in found_item["services"]
                if service["service_id"] == request_item.service_id
            ),
            None
        )

        if found_service is None:
            raise HTTPException(
                status_code=404,
                detail=f"Service not found: {request_item.service_id}"
            )

        # 6. Calculate price
        unit_price = found_service["price"]
        line_total = unit_price * request_item.quantity

        total += line_total

        quote_items.append({
            "item_id": found_item["item_id"],
            "item_name": found_item["item_name"],
            "service_id": found_service["service_id"],
            "service_name": found_service["service_name"],
            "quantity": request_item.quantity,
            "unit_price": unit_price,
            "line_total": line_total
        })

    return quote_items, total