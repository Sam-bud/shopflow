import json
import joblib
from pathlib import Path

from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression

from backend.ai.training.features import token_features
from backend.ai.training.label_map import LABEL_TO_ID, ID_TO_LABEL
from backend.ai.rag.retriever import get_rag_candidates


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

        # --------------------------------------------------
        # 1. Current token RAG scores
        # --------------------------------------------------

        token_candidates = get_rag_candidates(
            tokens[index]
        )

        token_item_score = (
            token_candidates["item"]["score"]
            if token_candidates["item"]
            else 0.0
        )

        token_service_score = (
            token_candidates["service"]["score"]
            if token_candidates["service"]
            else 0.0
        )


        # --------------------------------------------------
        # 2. Forward phrase RAG scores
        # Example:
        # dry -> "dry clean"
        # --------------------------------------------------

        forward_item_score = 0.0
        forward_service_score = 0.0

        if index < len(tokens) - 1:

            forward_text = (
                tokens[index]
                + " "
                + tokens[index + 1]
            )

            forward_candidates = get_rag_candidates(
                forward_text
            )

            forward_item_score = (
                forward_candidates["item"]["score"]
                if forward_candidates["item"]
                else 0.0
            )

            forward_service_score = (
                forward_candidates["service"]["score"]
                if forward_candidates["service"]
                else 0.0
            )


        # --------------------------------------------------
        # 3. Backward phrase RAG scores
        # Example:
        # clean -> "dry clean"
        # --------------------------------------------------

        backward_item_score = 0.0
        backward_service_score = 0.0

        if index > 0:

            backward_text = (
                tokens[index - 1]
                + " "
                + tokens[index]
            )

            backward_candidates = get_rag_candidates(
                backward_text
            )

            backward_item_score = (
                backward_candidates["item"]["score"]
                if backward_candidates["item"]
                else 0.0
            )

            backward_service_score = (
                backward_candidates["service"]["score"]
                if backward_candidates["service"]
                else 0.0
            )


        # --------------------------------------------------
        # 4. Build model features
        # --------------------------------------------------

        features = token_features(
            tokens,
            index,

            rag_item_score=token_item_score,
            rag_service_score=token_service_score,

            rag_forward_item_score=forward_item_score,
            rag_forward_service_score=forward_service_score,

            rag_backward_item_score=backward_item_score,
            rag_backward_service_score=backward_service_score
        )

        feature_rows.append(features)

        label_id = LABEL_TO_ID[
            labels[index]
        ]

        label_rows.append(label_id)


print("Training rows:", len(feature_rows))
print("Label rows:", len(label_rows))

print("\nClasses found:")
for class_id in sorted(set(label_rows)):
    print(
        class_id,
        "->",
        ID_TO_LABEL[class_id],
        "count =",
        label_rows.count(class_id)
    )


vectorizer = DictVectorizer(sparse=True)

X = vectorizer.fit_transform(feature_rows)
y = label_rows


model = LogisticRegression(
    max_iter=1000
)

model.fit(X, y)


print("\nWeight matrix shape:")
print(model.coef_.shape)

print("\nBias values:")
print(model.intercept_)

print("\nFirst class weights:")
print(model.coef_[0][:20])


MODELS_DIR = (
    Path(__file__).parent.parent
    / "models"
)

MODELS_DIR.mkdir(parents=True, exist_ok=True)


joblib.dump(
    model,
    MODELS_DIR / "order_nlu_v1_model.joblib"
)

joblib.dump(
    vectorizer,
    MODELS_DIR / "order_nlu_v1_vectorizer.joblib"
)


print("\nModel saved successfully")
print("Training complete")

print("Training samples:", X.shape[0])
print("Feature count:", X.shape[1])

print("\nClasses learned:")

for class_id in model.classes_:
    print(
        class_id,
        "->",
        ID_TO_LABEL[class_id]
    )