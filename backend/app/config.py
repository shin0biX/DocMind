from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Recto"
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
    # Storage lifecycle. An upload intent protects the object until the document
    # row is committed; allocations older than the retention window are treated
    # as abandoned by reconciliation, which never touches referenced objects.
    storage_gc_upload_pending_seconds: int = 3600
    storage_gc_retention_seconds: int = 86400
    storage_gc_batch_size: int = 200
    # Archive expansion is CPU-bound; this bounds how many uploads validate at once.
    archive_validation_concurrency: int = 2

    llm_provider: Literal["openai", "anthropic", "gemini", "groq", "ollama", "opencode-go", "fake"] = "fake"
    embedding_provider: Literal["openai", "gemini", "local", "fake"] = "fake"
    reranker: Literal["none", "local"] = "none"
    rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    llm_model_chat: str = "gpt-4o-mini"
    llm_model_fast: str = "gpt-4o-mini"
    llm_fallback_models: str = ""
    embedding_model: str = "text-embedding-3-small"
    embedding_dim: int = 1536
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    gemini_api_key: str | None = None
    groq_api_key: str | None = None
    groq_base_url: str = "https://api.groq.com/openai/v1"
    ollama_base_url: str = "http://127.0.0.1:11434/v1"
    opencode_api_key: str | None = None
    opencode_base_url: str = "https://opencode.ai/inference/go/openai/v1"
    opencode_go_session_id: str = "recto-local"
    anthropic_api_key: str | None = None
    anthropic_base_url: str = "https://api.anthropic.com/v1"

    retrieve_k_vector: int = 30
    retrieve_k_lexical: int = 30
    rerank_top_n: int = 6
    min_similarity: float = 0.30
    local_min_similarity: float = 0.12
    rerank_min_score: float = 0.0
    rerank_lexical_min_score: float = 0.22
    decompose_enabled: bool = True
    decompose_mode: Literal["auto", "model", "heuristic"] = "auto"
    decompose_max_components: int = 5
    decompose_timeout_seconds: float = 25.0
    multi_part_context_tokens: int = 6000
    multi_part_max_chunks: int = 16
    chat_allow_general: bool = True
    summary_context_tokens: int = 60000
    password_reset_ttl_minutes: int = 30
    email_verify_ttl_minutes: int = 1440
    # none | console | smtp | resend. "console" logs the message and keeps it in an outbox for
    # local development and tests, so verification and reset links work without a mail account.
    email_provider: Literal["none", "console", "smtp", "resend"] = "none"
    email_from: str = "Recto <no-reply@recto.local>"
    app_base_url: str = "http://localhost:5173"
    resend_api_key: str | None = None
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_starttls: bool = True
    summary_cache_ttl_seconds: int = 86400
    study_context_tokens: int = 16000
    # Claim verification: "lexical" is the deterministic overlap check only,
    # "hybrid" adds one batched entailment call to the fast model per answer.
    verify_mode: Literal["lexical", "hybrid"] = "hybrid"
    verify_timeout_seconds: float = 20.0
    verify_max_claims_per_call: int = 12
    verify_max_evidence_chars: int = 1800

    llm_timeout_seconds: int = 90
    llm_first_token_seconds: int = 30
    llm_idle_seconds: int = 45

    max_upload_mb: int = 100
    max_pages: int = 300
    # Archive and parser bounds. OOXML files are ZIP archives, so a small upload
    # can expand to gigabytes or contain hundreds of thousands of entries. Every
    # member is streamed against these limits; declared sizes are only a first pass.
    max_archive_entries: int = 2000
    max_archive_uncompressed_mb: int = 200
    max_archive_entry_mb: int = 50
    # Spreadsheets are grids: rows and cells are bounded so a 5 MB workbook with
    # a million formatted rows cannot occupy the worker.
    max_xlsx_sheets: int = 50
    max_xlsx_rows_per_sheet: int = 20000
    max_xlsx_cells: int = 200000
    # Parsing runs in a child process that is killed at this deadline.
    parse_timeout_seconds: int = 120
    preview_timeout_seconds: int = 90
    guest_max_files: int = 10
    guest_max_upload_mb: int = 50
    guest_max_pages: int = 100
    ocr_enabled: bool = False
    vision_ocr: bool = False
    vision_model: str | None = None
    # A page is treated as scanned when it has almost no text layer, or when an
    # image covers most of it and the text layer is only a header/footer.
    ocr_min_chars: int = 20
    ocr_sparse_chars: int = 200
    ocr_image_coverage: float = 0.5
    ocr_dpi: int = 200
    ocr_retry_dpi: int = 300
    ocr_concurrency: int = 3

    question_bank_concurrency: int = 3
    question_bank_retries: int = 1

    user_daily_cost_cap_usd: float = 2.00
    guest_daily_cost_cap_usd: float = 0.25
    rate_limit_per_min: int = 300
    # Addresses whose X-Forwarded-For header is believed (the reverse proxy). A
    # deployment behind nginx must list the proxy network here or every client
    # shares one rate-limit bucket keyed by the proxy address.
    trusted_proxy_cidrs: str = "127.0.0.1/32,::1/128"

    # Operational telemetry. The endpoint is process-local; set METRICS_TOKEN when
    # it is reachable from an untrusted network.
    metrics_enabled: bool = True
    metrics_token: str | None = None

    # A document processing run holds a database lease. A second delivery exits
    # immediately; a lease older than this is considered abandoned and retakeable.
    document_processing_stale_seconds: int = 900
    worker_heartbeat_ttl_seconds: int = 120

    jwt_secret: str = Field(..., min_length=32)
    cors_origins: str = "http://localhost:5173"
    cookie_secure: bool = False

    @model_validator(mode="after")
    def _check_s3(self) -> Settings:
        if self.storage_backend == "s3" and not self.s3_bucket:
            raise ValueError("S3_BUCKET is required when STORAGE_BACKEND=s3")
        return self

    @model_validator(mode="after")
    def _check_production_safety(self) -> Settings:
        if self.environment == "production":
            if self.jwt_secret.startswith("change-me"):
                raise ValueError("JWT_SECRET must be changed from default in production")
            origins = [o.strip() for o in self.cors_origins.split(",") if o.strip()]
            if not origins:
                raise ValueError("CORS_ORIGINS must list the web origin in production")
            if "*" in origins:
                raise ValueError("CORS_ORIGINS cannot contain '*' in production")
            if self.debug:
                raise ValueError("DEBUG must be false in production")
            if not self.cookie_secure:
                raise ValueError(
                    "COOKIE_SECURE must be true in production so the refresh cookie "
                    "is only sent over HTTPS"
                )
        return self

    @model_validator(mode="after")
    def _check_llm_credentials(self) -> Settings:
        if self.llm_provider == "groq" and not self.groq_api_key:
            raise ValueError("GROQ_API_KEY is required when LLM_PROVIDER=groq")
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        if self.llm_provider == "opencode-go" and not self.opencode_api_key:
            raise ValueError("OPENCODE_API_KEY is required when LLM_PROVIDER=opencode-go")
        if self.llm_provider == "anthropic" and not self.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is required when LLM_PROVIDER=anthropic")
        if (self.llm_provider == "gemini" or self.embedding_provider == "gemini") and not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is required when using gemini provider")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()