from __future__ import annotations

from app.config import settings
from app.providers.embeddings.base import EmbeddingProvider
from app.providers.embeddings.fake import FakeEmbeddingProvider


def get_embedding_provider() -> EmbeddingProvider:
    if settings.embedding_provider == "fake":
        return FakeEmbeddingProvider(dimension=settings.embedding_dim)
    raise NotImplementedError(f"Embedding provider {settings.embedding_provider} not implemented yet")
