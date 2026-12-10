import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

from backend.ai.rag.build_documents import build_documents


MODEL_NAME = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)


VECTOR_DIR = (
    Path(__file__).parent
    / "vectors"
)

VECTOR_DIR.mkdir(
    parents=True,
    exist_ok=True
)


print("Loading embedding model...")

embedding_model = SentenceTransformer(
    MODEL_NAME
)


documents = build_documents()

texts = [
    document["text"]
    for document in documents
]


print(
    f"Creating embeddings for "
    f"{len(texts)} documents..."
)


vectors = embedding_model.encode(
    texts,
    normalize_embeddings=True
)


print("Vector matrix shape:")
print(vectors.shape)


np.save(
    VECTOR_DIR / "YK_LAUNDRY_vectors.npy",
    vectors
)


with open(
    VECTOR_DIR / "YK_LAUNDRY_metadata.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        documents,
        file,
        ensure_ascii=False,
        indent=2
    )


print("\nVectors saved successfully.")