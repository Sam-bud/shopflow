import json
from pathlib import Path

from sklearn.feature_extraction import DictVectorizer

from features import token_features
from label_map import LABEL_TO_ID


DATA_FILE = (
    Path(__file__).parent
    / "data"
    / "order_nlu_v1.json"
)


with open(DATA_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)


feature_rows = []
label_rows = []


for record in records:

    tokens = record["tokens"]
    labels = record["labels"]

    for index in range(len(tokens)):

        features = token_features(tokens, index)

        feature_rows.append(features)

        label_id = LABEL_TO_ID[labels[index]]
        label_rows.append(label_id)


vectorizer = DictVectorizer(sparse=True)

X = vectorizer.fit_transform(feature_rows)

y = label_rows


print("Training samples:", X.shape[0])
print("Feature count:", X.shape[1])
print("Label count:", len(y))

print("\nX shape:", X.shape)

print("\nFirst 10 labels:")
print(y[:10])