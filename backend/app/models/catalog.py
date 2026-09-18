from pydantic import BaseModel

class ServiceOption(BaseModel):
    service_id: str
    service_name: str
    price: float

class Item(BaseModel):
    item_id: str
    item_name: str
    aliases: list[str]
    services: list[ServiceOption]

class Category(BaseModel):
    category_id: str
    category_name: str
    items: list[Item]

class Branch(BaseModel):
    branch_id: str
    branch_name: str
    whatsapp: str

class BusinessCatalog(BaseModel):
    business_id: str
    business_name: str
    currency: str
    branches: list[Branch]
    categories: list[Category]

class BranchCatalogResponse(BaseModel):
    business_id: str
    business_name: str
    branch: Branch
    currency: str
    categories: list[Category]