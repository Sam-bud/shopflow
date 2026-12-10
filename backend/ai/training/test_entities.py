from pathlib import Path

import joblib

from backend.ai.training.features import token_features
from backend.ai.training.label_map import ID_TO_LABEL
from backend.ai.nlu.entity_assembler import extract_entities
from backend.ai.nlu.order_assembler import assemble_order_lines
from backend.ai.nlu.normalizer import normalize_quantity


MODELS_DIR = (
    Path(__file__).parent.parent
    / "models"
)


model = joblib.load(
    MODELS_DIR / "order_nlu_v1_model.joblib"
)

vectorizer = joblib.load(
    MODELS_DIR / "order_nlu_v1_vectorizer.joblib"
)


text = "teen shirts wash and do pants dry clean"

tokens = text.split()


feature_rows = []

for index in range(len(tokens)):
    feature_rows.append(
        token_features(tokens, index)
    )


X = vectorizer.transform(feature_rows)

predictions = model.predict(X)


labels = [
    ID_TO_LABEL[prediction]
    for prediction in predictions
]


print("\nTOKEN PREDICTIONS\n")

for token, label in zip(tokens, labels):
    print(
        f"{token:<15}"
        f"{label}"
    )


entities = extract_entities(
    tokens,
    labels
)


print("\nEXTRACTED ENTITIES\n")

for entity in entities:
    print(
        f"{entity['type']:<12}"
        f"-> {entity['text']}"
    )

order_lines = assemble_order_lines(entities)

for line in order_lines:
    line["quantity"] = normalize_quantity(
        line["quantity_text"]
    )

print("\nORDER LINES\n")

for line in order_lines:
    print(line)    