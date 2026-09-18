import json
from pathlib import Path
from label_map import LABEL_TO_ID

DATA_FILE = (
    Path(__file__).parent
    / "data"
    / "order_nlu_v1.json"
)

with open(DATA_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

print(f"Loaded {len(records)} training records\n")

for index, record in enumerate(records, start=1):

    text = record["text"]
    tokens = record["tokens"]
    labels = record["labels"]

    print(f"Record {index}")
    print(f"Text: {text}")

    if len(tokens) != len(labels):
        print("ERROR: token count and label count do not match")
        print(f"Tokens: {len(tokens)}")
        print(f"Labels: {len(labels)}")
        print()
        continue

    for token, label in zip(tokens, labels):
        label_id = LABEL_TO_ID[label]
        print(f"{token:<15} -> "f"{label:<15} -> {label_id}")
        
    print("-" * 40)