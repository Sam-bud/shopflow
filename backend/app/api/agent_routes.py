from fastapi import APIRouter, HTTPException, Path
from httpx import request
from backend.app.services.agent import test_llm, interpret_order
from pydantic import BaseModel
import json
from pathlib import Path
from backend.app.models.order import OrderItemRequest
from backend.app.services.pricing import calculate_items

router = APIRouter()

BUSINESS_PATH = Path("backend/app/config")


@router.get("/agent/test")
def test_agent():
    result= test_llm()
    return {"response": result}

class AgentOrderRequest(BaseModel):
    business_id: str
    branch_id: str
    text: str

@router.post("/agent/order")
def agent_order(request: AgentOrderRequest):

     catalog_path = BUSINESS_PATH / f"{request.business_id}.json"

     if not catalog_path.exists():
         raise HTTPException(
             status_code=404,
             detail="Business not found"
         )

     with catalog_path.open("r", encoding="utf-8") as file:
         catalog = json.load(file)

         result= interpret_order(request.text, catalog,
                                 request.business_id,request.branch_id)

         if result.get("status") == "NEEDS_CLARIFICATION":
          return {
        "status": "NEEDS_CLARIFICATION",
        "message": result.get("message"),
        "user_text": request.text
    }

         request_items = [
           OrderItemRequest(**item)
          for item in result["items"]
]

         quote_items, total = calculate_items(
            catalog,
            request_items
)

     return {
    "user_text": request.text,
    "interpreted_items": result["items"],
    "quote_items": quote_items,
    "currency": catalog["currency"],
    "total": total
}
