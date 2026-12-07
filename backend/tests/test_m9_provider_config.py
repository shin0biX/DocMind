"""M9 — provider/model configuration must fail at boot, not on first use.

The checks are syntactic and local: a valid identifier the provider does not
serve is a runtime condition, not a configuration error, and startup must never
make a network request to discover models.
"""

from __future__ import annotations

import socket

import pytest
from app.config import Settings
from pydantic import ValidationError

BASE = {
    "DATABASE_URL": "postgresql+asyncpg://recto:recto@localhost:5432/recto",
    "REDIS_URL": "redis://localhost:6379/0",
    "JWT_SECRET": "x" * 48,
}
KEY = "sk-test-not-a-real-secret-value"


def _settings(**overrides) -> Settings:
    return Settings(**{**BASE, **overrides})


def test_valid_openai_configuration_constructs():
    parsed = _settings(
        llm_provider="openai",
        openai_api_key=KEY,
        llm_model_chat="gpt-4o-mini",
        llm_model_fast=" gpt-4o-mini ",
        embedding_provider="openai",
        embedding_model="text-embedding-3-small",
        embedding_dim=1536,
    )
    assert parsed.llm_model_fast == "gpt-4o-mini"


@pytest.mark.parametrize(
    "model",
    [
        "claude-3-5-sonnet-20241022",
        "meta-llama/Llama-3.1-8B",
        "models/gemini-1.5-pro",
        "qwen2.5:7b",
        "gpt-4o-mini@2024-07-18",
    ],
)
def test_provider_specific_identifiers_are_accepted(model):
    assert _settings(llm_provider="ollama", llm_model_chat=model).llm_model_chat == model


@pytest.mark.parametrize("field", ["llm_model_chat", "llm_model_fast"])
@pytest.mark.parametrize("value", ["", "   ", "\n\t"])
def test_empty_model_identifiers_are_rejected(field, value):
    with pytest.raises(ValidationError, match="non-empty model identifier"):
        _settings(llm_provider="ollama", **{field: value})


@pytest.mark.parametrize("value", ["gpt 4o", "model; drop table", "🦙", "a" * 200])
def test_malformed_model_identifiers_are_rejected(value):
    with pytest.raises(ValidationError, match="not a valid model identifier"):
        _settings(llm_provider="ollama", llm_model_chat=value)


@pytest.mark.parametrize(
    ("provider", "field"),
    [
        ("openai", "openai_api_key"),
        ("anthropic", "anthropic_api_key"),
        ("groq", "groq_api_key"),
        ("opencode-go", "opencode_api_key"),
    ],
)
def test_missing_credentials_are_rejected(provider, field):
    with pytest.raises(ValidationError, match=f"{field.upper()} is required"):
        _settings(llm_provider=provider, **{field: None})


def test_whitespace_credential_is_treated_as_missing():
    with pytest.raises(ValidationError, match="OPENAI_API_KEY is required"):
        _settings(llm_provider="openai", openai_api_key="   ")


def test_credentials_are_not_echoed_in_errors():
    with pytest.raises(ValidationError) as excinfo:
        _settings(llm_provider="openai", openai_api_key="", llm_model_chat="bad model")
    assert KEY not in str(excinfo.value)


def test_fake_provider_does_not_require_a_model():
    parsed = _settings(llm_provider="fake", llm_model_chat="", llm_model_fast="")
    assert parsed.llm_model_chat == ""


def test_custom_openai_endpoint_is_supported_and_normalised():
    parsed = _settings(
        llm_provider="openai",
        openai_api_key=KEY,
        openai_base_url="https://llm.internal.example/v1/",
    )
    assert parsed.openai_base_url == "https://llm.internal.example/v1"


@pytest.mark.parametrize("field", ["openai_base_url", "ollama_base_url", "opencode_base_url", "groq_base_url"])
@pytest.mark.parametrize("value", ["not-a-url", "ftp://host/v1", "http://", "//host", "   "])
def test_invalid_base_urls_are_rejected(field, value):
    with pytest.raises(ValidationError, match="must be"):
        _settings(**{field: value})


def test_localhost_http_endpoint_is_allowed_for_ollama():
    parsed = _settings(ollama_base_url="http://127.0.0.1:11434/v1")
    assert parsed.ollama_base_url == "http://127.0.0.1:11434/v1"


@pytest.mark.parametrize(
    "field",
    [
        "llm_timeout_seconds",
        "llm_first_token_seconds",
        "llm_idle_seconds",
        "verify_timeout_seconds",
        "decompose_timeout_seconds",
        "parse_timeout_seconds",
        "preview_timeout_seconds",
    ],
)
@pytest.mark.parametrize("value", [0, -1])
def test_non_positive_timeouts_are_rejected(field, value):
    with pytest.raises(ValidationError, match="must be positive"):
        _settings(**{field: value})


@pytest.mark.parametrize("dim", [0, 4, 8193])
def test_out_of_range_embedding_dimensions_are_rejected(dim):
    with pytest.raises(ValidationError, match="EMBEDDING_DIM must be between"):
        _settings(embedding_provider="openai", openai_api_key=KEY, embedding_dim=dim)


def test_known_model_dimension_mismatch_is_rejected():
    with pytest.raises(ValidationError, match="does not match text-embedding-3-small"):
        _settings(embedding_provider="openai", openai_api_key=KEY, embedding_dim=1024)


def test_unknown_model_dimension_is_left_to_the_operator():
    parsed = _settings(
        embedding_provider="openai",
        openai_api_key=KEY,
        embedding_model="acme-embed-1024",
        embedding_dim=1024,
    )
    assert parsed.embedding_dim == 1024


def test_duplicate_fallback_models_are_rejected():
    with pytest.raises(ValidationError, match="duplicate entries"):
        _settings(llm_fallback_models="gpt-4o-mini, gpt-4o-mini ")


def test_fallback_repeating_the_primary_model_is_rejected():
    with pytest.raises(ValidationError, match="repeats the primary model"):
        _settings(llm_model_chat="gpt-4o-mini", llm_fallback_models="gpt-4o-mini")


def test_invalid_fallback_entry_is_rejected():
    with pytest.raises(ValidationError, match="not a valid model identifier"):
        _settings(llm_fallback_models="gpt-4o-mini, not a model")


def test_startup_makes_no_network_calls(monkeypatch):
    def _no_network(*_args, **_kwargs):
        raise AssertionError("configuration must not open sockets")

    monkeypatch.setattr(socket, "socket", _no_network)
    monkeypatch.setattr(socket, "create_connection", _no_network)
    parsed = _settings(
        llm_provider="openai",
        openai_api_key=KEY,
        openai_base_url="https://api.openai.com/v1",
        embedding_provider="openai",
        embedding_model="text-embedding-3-small",
    )
    assert parsed.llm_provider == "openai"


def test_local_reranker_requires_a_model_name():
    with pytest.raises(ValidationError, match="RERANK_MODEL must be a non-empty"):
        _settings(reranker="local", rerank_model="  ")
