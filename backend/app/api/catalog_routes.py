import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from backend.app.models.catalog import BranchCatalogResponse
from difflib import SequenceMatcher

router = APIRouter()

CATALOG_PATH = Path("backend/app/config/catalog.json")

@router.get(
    "/businesses/{business_id}/branches/{branch_id}/catalog",
    response_model=BranchCatalogResponse
)

def get_catalog(
    business_id: str,
    branch_id: str
):
    """
    Get the catalog file for a specific branch of a business.
    """
    with CATALOG_PATH.open("r", encoding = "utf-8") as file:
        data = json.load(file)

        branch = next(
    (b for b in data["branches"] if b["branch_id"] == branch_id),
    None
      )

    if branch is None:
     raise HTTPException(
        status_code=404,
        detail="Branch not found"
    )

    if data["business_id"] != business_id:
     raise HTTPException(
        status_code=404,
        detail="Business not found"
    )


    return BranchCatalogResponse(
    business_id=data["business_id"],
    business_name=data["business_name"],
    branch=branch,
    currency=data["currency"],
    categories=data["categories"]
)

@router.get(
    "/businesses/{business_id}/branches/{branch_id}/catalog/search"
)
def search_catalog(
    business_id: str,
    branch_id: str,
    q: str
):
    with CATALOG_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if data["business_id"] != business_id:
        raise HTTPException(
            status_code=404,
            detail="Business not found"
        )

    branch = next(
        (b for b in data["branches"] if b["branch_id"] == branch_id),
        None
    )

    if branch is None:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    query = q.lower()

    results = []

    for category in data["categories"]:
     for item in category["items"]:

        searchable_words = [
            item["item_name"].lower(),
            *[alias.lower() for alias in item["aliases"]]
        ]
        matched = False
        for word in searchable_words:
            # Normal exact/partial match
            if query in word:
                matched = True
                
            # Spelling/fuzzy match
            score = SequenceMatcher(None, query, word).ratio()
            print(f"{query} vs {word} = {score}")
            """print(f"item:",item)"""
            print(f"{matched}")

            if   score >= 0.75:
                results.append(item)
                return {
    "query": q,
    "results": results
}

