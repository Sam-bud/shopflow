from pathlib import Path

import joblib

from backend.ai.training.features import token_features
from backend.ai.training.label_map import ID_TO_LABEL
from backend.ai.rag.retriever import get_rag_candidates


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


text = "please dry clean 2 pants"

tokens = text.split()

feature_rows = []


for index in range(len(tokens)):

    # --------------------------------------------------
    # 1. Current token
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
    # 2. Forward phrase
    # example: dry -> "dry clean"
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
    # 3. Backward phrase
    # example: clean -> "dry clean"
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
    # 4. Build exactly the same features as training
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


X = vectorizer.transform(feature_rows)

predictions = model.predict(X)

probabilities = model.predict_proba(X)


print(f"\nSentence: {text}\n")


for token, prediction, probability_row in zip(
    tokens,
    predictions,
    probabilities
):

    label = ID_TO_LABEL[prediction]

    confidence = max(probability_row)

    print(
        f"{token:<15}"
        f"{label:<15}"
        f"confidence={confidence:.2f}"
    )