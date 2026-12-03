from __future__ import annotations

import math

from app.config import settings
from app.providers.embeddings.base import EmbeddingProvider
from google import genai
from google.genai import types


def _normalize(vector: list[float], dimension: int) -> list[float]:
    if len(vector) > dimension:
        vector = vector[:dimension]
    elif len(vector) < dimension:
        vector = vector + [0.0] * (dimension - len(vector))
    norm = math.sqrt(sum(v * v for v in vector))
    if norm > 0:
        vector = [v / norm for v in vector]
    return vector


class GeminiEmbeddingProvider(EmbeddingProvider):
    """Dense embeddings via the official Google Gen AI SDK."""

    def __init__(self, *, api_key: str, model: str, dimension: int) -> None:
        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        out: list[list[float]] = []
        for start in range(0, len(texts), 64):
            batch = texts[start:start + 64]
            response = await self._client.aio.models.embed_content(
                model=self._model,
                contents=batch,
                config=types.EmbedContentConfig(output_dimensionality=self._dimension),
            )
            for item in response.embeddings or []:
                out.append(_normalize(list(item.values or []), self._dimension))
        return out


def build_gemini_embeddings() -> GeminiEmbeddingProvider:
    return GeminiEmbeddingProvider(
        api_key=settings.gemini_api_key or "",
        model=settings.embedding_model,
        dimension=settings.embedding_dim,
    )
