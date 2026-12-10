from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import json
from pathlib import Path

from backend.ai.nlu.interpreter import interpret
from backend.app.models.order import OrderItemRequest
from backend.app.services.pricing import calculate_items


router = APIRouter()

BUSINESS_PATH = Path("backend/app/config")


class AgentOrderRequest(BaseModel):
    business_id: str
    branch_id: str
    text: str


@router.get("/agent/test")
def test_agent():
    return {
        "status": "OK",
        "engine": "LOCAL_NLU_RAG"
    }


@router.post("/agent/order")
def agent_order(request: AgentOrderRequest):

    # --------------------------------------------------
    # 1. Load business catalog
    # --------------------------------------------------

    catalog_path = (
        BUSINESS_PATH
        / f"{request.business_id}.json"
    )

    if not catalog_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Business not found"
        )

    with catalog_path.open(
        "r",
        encoding="utf-8"
    ) as file:
        catalog = json.load(file)


    # --------------------------------------------------
    # 2. Run our local NLU + RAG pipeline
    # --------------------------------------------------

    result = interpret(
        request.text,
        request.business_id
    )

    order_lines = result.get(
        "order_lines",
        []
    )


    # --------------------------------------------------
    # 3. Nothing understood
    # --------------------------------------------------

    if not order_lines:

        return {
            "status": "NEEDS_CLARIFICATION",
            "message": (
                "I could not understand the order. "
                "Please mention quantity, item and service."
            ),
            "user_text": request.text
        }


    # --------------------------------------------------
    # 4. Check business validation
    # --------------------------------------------------

    invalid_lines = [
        line
        for line in order_lines
        if not line.get("valid")
    ]

    if invalid_lines:

        message = invalid_lines[0].get(
            "error",
            "Please clarify the order."
        )

        return {
            "status": "NEEDS_CLARIFICATION",
            "message": message,
            "user_text": request.text
        }


    # --------------------------------------------------
    # 5. Convert AI output into existing order format
    # --------------------------------------------------

    interpreted_items = []

    for line in order_lines:

        interpreted_items.append({
            "item_id": line["item_id"],
            "service_id": line["service_id"],
            "quantity": line["quantity"]
        })


    # --------------------------------------------------
    # 6. Use existing pricing flow
    # --------------------------------------------------

    request_items = [
        OrderItemRequest(**item)
        for item in interpreted_items
    ]

    quote_items, total = calculate_items(
        catalog,
        request_items
    )


    # --------------------------------------------------
    # 7. Same response structure frontend expects
    # --------------------------------------------------

    return {
        "user_text": request.text,
        "interpreted_items": interpreted_items,
        "quote_items": quote_items,
        "currency": catalog["currency"],
        "total": total
    }