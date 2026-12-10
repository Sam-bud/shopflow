import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)

VECTOR_DIR = (
    Path(__file__).parent
    / "vectors"
)


embedding_model = SentenceTransformer(MODEL_NAME)

vectors = np.load(
    VECTOR_DIR / "YK_LAUNDRY_vectors.npy"
)

with open(
    VECTOR_DIR / "YK_LAUNDRY_metadata.json",
    "r",
    encoding="utf-8"
) as file:
    metadata = json.load(file)


def search(query, top_k=3):

    query_vector = embedding_model.encode(
        query,
        normalize_embeddings=True
    )

    scores = vectors @ query_vector

    best_indexes = np.argsort(scores)[::-1][:top_k]

    results = []

    for index in best_indexes:
        results.append({
            "score": float(scores[index]),
            "document": metadata[index]
        })

    return results






def search_by_type(query, entity_type, top_k=1):

    query_vector = embedding_model.encode(
        query,
        normalize_embeddings=True
    )

    results = []

    for index, document in enumerate(metadata):

        if document["type"] != entity_type:
            continue

        score = float(
            vectors[index] @ query_vector
        )

        results.append({
            "score": score,
            "document": document
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]


def get_rag_candidates(query):

    item_results = search_by_type(
        query,
        "ITEM",
        top_k=1
    )

    service_results = search_by_type(
        query,
        "SERVICE",
        top_k=1
    )

    return {
        "item": item_results[0]
        if item_results else None,

        "service": service_results[0]
        if service_results else None
    }

def get_resolution_candidates(
    query,
    entity_type,
    top_k=2
):
    results = search_by_type(
        query,
        entity_type,
        top_k=top_k
    )

    if not results:
        return {
            "best": None,
            "second": None,
            "margin": 0.0
        }

    best = results[0]

    second = (
        results[1]
        if len(results) > 1
        else None
    )

    second_score = (
        second["score"]
        if second
        else 0.0
    )

    margin = (
        best["score"]
        - second_score
    )

    return {
        "best": best,
        "second": second,
        "margin": margin
    }

if __name__ == "__main__":

    for query in [
        "pants",
        "shrt",
        "dry clean",
        "somethingunknown"
    ]:

        print("\n========================")
        print("QUERY:", query)

        item_result = get_resolution_candidates(
            query,
            "ITEM"
        )

        print("\nITEM:")
        print("BEST:", item_result["best"])
        print("SECOND:", item_result["second"])
        print("MARGIN:", item_result["margin"])