from pydantic import BaseModel

class OrderItemRequest(BaseModel):
    item_id: str
    service_id: str
    quantity: int

class QuoteRequest(BaseModel):
    business_id: str
    branch_id: str
    items: list[OrderItemRequest]

class ConfirmOrderRequest(BaseModel):
    business_id: str
    branch_id: str
    confirmed_total: float
    items: list[OrderItemRequest]    

class OrderItemRequest(BaseModel):
    item_id: str
    service_id: str
    quantity: int

class QuoteRequest(BaseModel):
    business_id: str
    branch_id: str
    items: list[OrderItemRequest]

class ConfirmOrderRequest(BaseModel):
    business_id: str
    branch_id: str
    quoted_branch_id: str
    confirmed_total: float
    items: list[OrderItemRequest]