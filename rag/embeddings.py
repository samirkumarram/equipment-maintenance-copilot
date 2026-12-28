import math

import httpx

from api.config import get_settings

EMBEDDING_DIMENSION = 768


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    settings = get_settings()

    url = f"{settings.ollama_base_url.rstrip('/')}/api/embed"

    response = httpx.post(url, json={"model": settings.embed_model, "input": texts}, timeout=120.0)
    response.raise_for_status()

    data = response.json()
    embeddings = data.get("embeddings")

    if not isinstance(embeddings, list):
        raise TypeError("Ollama response does not contain valid embeddings")

    if len(embeddings) != len(texts):
        raise ValueError("Ollama returned an unexpected number of embeddings")

    for index, embedding in enumerate(embeddings):
        if not isinstance(embedding, list):
            raise TypeError(f"Embedding {index} is not a list")

        if len(embedding) != EMBEDDING_DIMENSION:
            raise ValueError(
                f"Embedding {index} has {len(embedding)} dimensions; expected {EMBEDDING_DIMENSION}"
            )

        if not all(isinstance(value, (int, float)) and math.isfinite(value) for value in embedding):
            raise ValueError(f"Embedding {index} contains invalid numeric values")

    return embeddings
