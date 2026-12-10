import json
from pathlib import Path


BUSINESS_FILE = (
    Path(__file__).parent.parent.parent
    / "app"
    / "config"
    / "YK_LAUNDRY.json"
)


def build_documents():

    with open(
        BUSINESS_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        business = json.load(file)

    documents = []

    for category in business["categories"]:

        for item in category["items"]:

            item_aliases = item.get(
                "aliases",
                []
            )

            documents.append({
                "business_id": business["business_id"],
                "type": "ITEM",
                "id": item["item_id"],
                "name": item["item_name"],
                "category_id": category["category_id"],
                "text": (
                    f"Item: {item['item_name']}. "
                    f"Aliases: {', '.join(item_aliases)}."
                )
            })

            for service in item["services"]:

                documents.append({
                    "business_id": business["business_id"],
                    "type": "SERVICE",
                    "id": service["service_id"],
                    "name": service["service_name"],
                    "item_id": item["item_id"],
                    "text": (
                        f"Service: {service['service_name']} "
                        f"for item {item['item_name']}."
                    )
                })

    return documents


if __name__ == "__main__":

    documents = build_documents()

    for document in documents:
        print(document)