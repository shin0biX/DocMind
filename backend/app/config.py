from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "DocMind"
    environment: str = "development"
    debug: bool = False

    database_url: str = Field(..., description="Postgres async URL, e.g. postgresql+asyncpg://...")
    redis_url: str = Field(..., description="Redis URL")

    storage_backend: Literal["local", "s3"] = "local"
    storage_local_path: str = "./data/storage"
    s3_bucket: str | None = None
    s3_endpoint_url: str | None = None
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_region: str = "us-east-1"

    llm_provider: Literal["openai", "anthropic", "fake"] = "fake"
    embedding_provider: Literal["openai", "local", "fake"] = "fake"
    reranker: Literal["none", "local"] = "none"
    llm_model_chat: str = "gpt-4o-mini"
    llm_model_fast: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 1536

    retrieve_k_vector: int = 30
    retrieve_k_lexical: int = 30
    rerank_top_n: int = 6
    min_similarity: float = 0.30
    summary_context_tokens: int = 60000

    max_upload_mb: int = 25
    max_pages: int = 300
    ocr_enabled: bool = False

    user_daily_cost_cap_usd: float = 2.00
    guest_daily_cost_cap_usd: float = 0.25

    jwt_secret: str = Field(..., min_length=32)
    cors_origins: str = "http://localhost:5173"

    @model_validator(mode="after")
    def _check_s3(self) -> "Settings":
        if self.storage_backend == "s3" and not self.s3_bucket:
            raise ValueError("S3_BUCKET is required when STORAGE_BACKEND=s3")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()