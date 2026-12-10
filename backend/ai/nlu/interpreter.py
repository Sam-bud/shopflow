from pathlib import Path

import joblib

from backend.ai.training.features import token_features
from backend.ai.training.label_map import ID_TO_LABEL
from backend.ai.rag.retriever import get_rag_candidates
from backend.ai.nlu.entity_assembler import extract_entities
from backend.ai.nlu.order_assembler import assemble_order_lines
from backend.ai.nlu.normalizer import normalize_quantity
from backend.ai.nlu.catalog_resolver import (
    validate_and_price_order_lines
)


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


def interpret(text, business_id):

    tokens = text.lower().split()

    feature_rows = []

    for index in range(len(tokens)):

        # ---------------------------------------
        # Current token RAG
        # ---------------------------------------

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


        # ---------------------------------------
        # Forward phrase RAG
        # ---------------------------------------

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


        # ---------------------------------------
        # Backward phrase RAG
        # ---------------------------------------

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


        # ---------------------------------------
        # Build model features
        # ---------------------------------------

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


    # ---------------------------------------
    # Model prediction
    # ---------------------------------------

    X = vectorizer.transform(feature_rows)

    predictions = model.predict(X)

    labels = [
        ID_TO_LABEL[prediction]
        for prediction in predictions
    ]


    # ---------------------------------------
    # Build entities
    # ---------------------------------------

    entities = extract_entities(
        tokens,
        labels
    )


    # ---------------------------------------
    # Build order lines
    # ---------------------------------------

    order_lines = assemble_order_lines(
        entities
    )


    # ---------------------------------------
    # Normalize quantity
    # ---------------------------------------

    for order_line in order_lines:

    # ---------------------------------------
    # Normalize quantity
    # ---------------------------------------

     quantity_text = order_line.get(
        "quantity_text"
    )

     if quantity_text:

        order_line["quantity"] = (
            normalize_quantity(
                quantity_text
            )
        )


    # ---------------------------------------
    # Resolve item to canonical ID
    # ---------------------------------------

     item_text = order_line.get(
        "item_text"
    )

     if item_text:

        item_candidates = get_rag_candidates(
            item_text
        )

        if item_candidates["item"]:

            order_line["item_id"] = (
                item_candidates["item"]
                ["document"]["id"]
            )

            order_line["item_name"] = (
                item_candidates["item"]
                ["document"]["name"]
            )

            order_line["item_score"] = (
                item_candidates["item"]
                ["score"]
            )


    # ---------------------------------------
    # Resolve service to canonical ID
    # ---------------------------------------

     service_text = order_line.get(
        "service_text"
    )

     if service_text:

        service_candidates = get_rag_candidates(
            service_text
        )

        if service_candidates["service"]:

            order_line["service_id"] = (
                service_candidates["service"]
                ["document"]["id"]
            )

            order_line["service_name"] = (
                service_candidates["service"]
                ["document"]["name"]
            )

            order_line["service_score"] = (
                service_candidates["service"]
                ["score"]
    
            )
    order_lines = validate_and_price_order_lines(
    order_lines,
    business_id=business_id
)

    return {
        "text": text,
        "tokens": tokens,
        "labels": labels,
        "entities": entities,
        "order_lines": order_lines
    }


if __name__ == "__main__":

    result = interpret(
        "please dry clean 2 pants",
        "YK_LAUNDRY"
    )

    print("\nRESULT:\n")

    print(result)