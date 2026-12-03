from __future__ import annotations

from app.config import settings
from app.providers.embeddings.base import EmbeddingProvider
from app.providers.embeddings.fake import FakeEmbeddingProvider
from app.providers.embeddings.gemini import build_gemini_embeddings
from app.providers.embeddings.local import LocalEmbeddingProvider
from app.providers.embeddings.openai import build_openai_embeddings


def get_embedding_provider() -> EmbeddingProvider:
    if settings.embedding_provider == "local":
        return LocalEmbeddingProvider(dimension=settings.embedding_dim)
    if settings.embedding_provider == "openai":
        return build_openai_embeddings()
    if settings.embedding_provider == "gemini":
        return build_gemini_embeddings()
    return FakeEmbeddingProvider(dimension=settings.embedding_dim)


__all__ = ["EmbeddingProvider", "get_embedding_provider"]
