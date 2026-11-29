from __future__ import annotations

from app.config import settings
from app.providers.embeddings.base import EmbeddingProvider
from openai import AsyncOpenAI


class OpenAIEmbeddingProvider(EmbeddingProvider):
    """Embeddings from any OpenAI-compatible /embeddings endpoint."""

    def __init__(self, *, api_key: str, base_url: str | None, model: str, dimension: int) -> None:
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=60.0, max_retries=2)
        self._model = model
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, texts: list[str]) -> list[list[float]]:
        out: list[list[float]] = []
        for start in range(0, len(texts), 64):
            batch = texts[start:start + 64]
            response = await self._client.embeddings.create(model=self._model, input=batch)
            for item in response.data:
                vector = list(item.embedding)
                if len(vector) > self._dimension:
                    vector = vector[: self._dimension]
                elif len(vector) < self._dimension:
                    vector = vector + [0.0] * (self._dimension - len(vector))
                out.append(vector)
        return out


def build_openai_embeddings() -> OpenAIEmbeddingProvider:
    return OpenAIEmbeddingProvider(
        api_key=settings.openai_api_key or "",
        base_url=settings.openai_base_url,
        model=settings.embedding_model,
        dimension=settings.embedding_dim,
    )
