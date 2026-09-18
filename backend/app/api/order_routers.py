import json
from pathlib import Path
from urllib import request

from fastapi import APIRouter, HTTPException
from backend.app.models.order import ConfirmOrderRequest, QuoteRequest
from backend.app.services.pricing import calculate_items
from backend.app.services.whatsapp import build_whatsapp_message
from backend.app.services.whatsapp import (build_whatsapp_message, build_whatsapp_url)

router = APIRouter()

BUSINESS_PATH = Path("backend/app/config")
@router.post("/orders/quote")
def calculate_quote(request: QuoteRequest):

    # 1. Find the business catalog file
    catalog_path = BUSINESS_PATH / f"{request.business_id}.json"

    if not catalog_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Business not found"
        )

    # 2. Read the business catalog
    with catalog_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    # 3. Validate branch
    branch = next(
        (
            b for b in data["branches"]
            if b["branch_id"] == request.branch_id
        ),
        None
    )

    if branch is None:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    # 4. Calculate quote using pricing service
    quote_items, total = calculate_items(
        data,
        request.items
    )

    # 5. Return calculated quote
    return {
        "business_id": request.business_id,
        "branch_id": request.branch_id,
        "currency": data["currency"],
        "items": quote_items,
        "total": total
    }
@router.post("/orders/confirm")
def confirm_order(request: ConfirmOrderRequest):

    catalog_path = BUSINESS_PATH / f"{request.business_id}.json"

    if not catalog_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Business not found"
        )

    with catalog_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    print(f"Confirming order for business {request.business_id}, branch {request.branch_id}")
    # Compare branch used for quote with branch being confirmed
    if request.branch_id != request.quoted_branch_id:
     return {
        "confirmed": False,
        "reason": "BRANCH_CHANGED",
        "quoted_branch_id": request.quoted_branch_id,
        "current_branch_id": request.branch_id
    }

    # Validate branch
    branch = next(
    (
        b for b in data["branches"]
        if b["branch_id"] == request.branch_id
    ),
    None
)

    if branch is None:
     raise HTTPException(
        status_code=404,
        detail="Branch not found"
    )

    # Recalculate using backend prices
    quote_items, calculated_total = calculate_items(
        data,
        request.items
    )

    # Compare with the amount customer confirmed
    if calculated_total != request.confirmed_total:
        return {
            "confirmed": False,
            "reason": "PRICE_CHANGED",
            "confirmed_total": request.confirmed_total,
            "new_total": calculated_total,
            "currency": data["currency"],
            "items": quote_items
        }

    message = build_whatsapp_message(
    data["business_name"],
    branch["branch_name"],
    quote_items,
    calculated_total,
    data["currency"]
)

    whatsapp_url = build_whatsapp_url( 
    branch["whatsapp"],
    message
)

    return {
        "confirmed": True,
        "business_id": request.business_id,
        "branch_id": request.branch_id,
        "total": calculated_total,
        "currency": data["currency"],
        "items": quote_items,
        "whatsapp_number": branch["whatsapp"],
        "whatsapp_message": message,
        "whatsapp_url": whatsapp_url
    }