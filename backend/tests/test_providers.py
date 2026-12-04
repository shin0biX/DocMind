import pytest
from app.config import Settings
from app.providers.llm.openai import OpenAICompatibleProvider
from pydantic import ValidationError


def test_openai_compatible_json_decoding():
    assert OpenAICompatibleProvider._decode_json('{"value": 42}') == {"value": 42}
    assert OpenAICompatibleProvider._decode_json('```json\n{"value": 42}\n```') == {"value": 42}
    with pytest.raises(TypeError):
        OpenAICompatibleProvider._decode_json("[1, 2]")


def test_groq_requires_api_key():
    with pytest.raises(ValidationError, match="GROQ_API_KEY"):
        Settings(
            database_url="postgresql+asyncpg://docmind:docmind@localhost/docmind",
            redis_url="redis://localhost:6379/0",
            jwt_secret="x" * 32,
            llm_provider="groq",
            groq_api_key=None,
            _env_file=None,
        )


def test_groq_settings_accept_key():
    settings = Settings(
        database_url="postgresql+asyncpg://docmind:docmind@localhost/docmind",
        redis_url="redis://localhost:6379/0",
        jwt_secret="x" * 32,
        llm_provider="groq",
        groq_api_key="test-key",
        _env_file=None,
    )
    assert settings.llm_provider == "groq"
    assert settings.groq_base_url == "https://api.groq.com/openai/v1"


def test_ollama_settings_need_no_api_key():
    settings = Settings(
        database_url="postgresql+asyncpg://docmind:docmind@localhost/docmind",
        redis_url="redis://localhost:6379/0",
        jwt_secret="x" * 32,
        llm_provider="ollama",
        _env_file=None,
    )
    assert settings.llm_provider == "ollama"
    assert settings.ollama_base_url == "http://127.0.0.1:11434/v1"


def test_opencode_go_requires_api_key():
    with pytest.raises(ValidationError, match="OPENCODE_API_KEY"):
        Settings(
            database_url="postgresql+asyncpg://docmind:docmind@localhost/docmind",
            redis_url="redis://localhost:6379/0",
            jwt_secret="x" * 32,
            llm_provider="opencode-go",
            opencode_api_key=None,
            _env_file=None,
        )


def test_opencode_go_session_header():
    provider = OpenAICompatibleProvider(
        api_key="test-key",
        base_url="https://opencode.ai/inference/go/openai/v1",
        model="hy4-flash-free",
        name="opencode-go",
        headers={"User-Agent": "docmind/0.1", "x-opencode-session": "docmind-local"},
    )
    assert provider._headers_for(None) is None
    assert provider._headers_for("ses_chat_1") == {"x-opencode-session": "ses_chat_1"}


def test_gemini_requires_api_key():
    with pytest.raises(ValidationError, match="GEMINI_API_KEY"):
        Settings(
            database_url="postgresql+asyncpg://docmind:docmind@localhost/docmind",
            redis_url="redis://localhost:6379/0",
            jwt_secret="x" * 32,
            llm_provider="gemini",
            gemini_api_key=None,
            _env_file=None,
        )
    with pytest.raises(ValidationError, match="GEMINI_API_KEY"):
        Settings(
            database_url="postgresql+asyncpg://docmind:docmind@localhost/docmind",
            redis_url="redis://localhost:6379/0",
            jwt_secret="x" * 32,
            embedding_provider="gemini",
            gemini_api_key=None,
            _env_file=None,
        )


def test_gemini_provider_message_formatting():
    from app.providers.llm.gemini import GeminiProvider

    system_instruction, steps = GeminiProvider._split_and_format([
        {"role": "system", "content": "Be concise."},
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello"},
        {"role": "user", "content": "Total?"},
    ])
    assert system_instruction == "Be concise."
    assert steps == [
        {"type": "user_input", "content": [{"type": "text", "text": "Hi"}]},
        {"type": "model_output", "content": [{"type": "text", "text": "Hello"}]},
        {"type": "user_input", "content": [{"type": "text", "text": "Total?"}]},
    ]


@pytest.mark.asyncio
async def test_gemini_provider_stream_json_and_vision():
    from types import SimpleNamespace

    from app.providers.llm.gemini import GeminiProvider

    calls: list[dict] = []

    class _FakeInteractions:
        async def create(self, **kwargs):
            calls.append(kwargs)
            if kwargs.get("stream"):
                async def _gen():
                    yield SimpleNamespace(event_type="interaction.created")
                    yield SimpleNamespace(
                        event_type="step.delta",
                        delta=SimpleNamespace(type="thought", text="thinking..."),
                    )
                    yield SimpleNamespace(
                        event_type="step.delta",
                        delta=SimpleNamespace(type="text", text="Hello "),
                    )
                    yield SimpleNamespace(
                        event_type="step.delta",
                        delta=SimpleNamespace(type="text", text="world"),
                    )

                return _gen()
            if kwargs.get("response_format"):
                return SimpleNamespace(output_text='{"vendor": "ACME"}')
            return SimpleNamespace(output_text="Transcribed text")

    provider = GeminiProvider(api_key="test-key", model="gemini-4-hydrogen")
    provider._client = SimpleNamespace(aio=SimpleNamespace(interactions=_FakeInteractions()))

    chunks = [tok async for tok in provider.stream([{"role": "user", "content": "Hi"}])]
    assert "".join(chunks) == "Hello world"
    assert calls[0]["store"] is False

    data = await provider.complete_json(
        [{"role": "user", "content": "Extract"}],
        schema={"type": "object", "properties": {"vendor": {"type": "string"}}},
    )
    assert data == {"vendor": "ACME"}
    assert calls[1]["response_format"]["mime_type"] == "application/json"
    assert "schema" in calls[1]["response_format"]

    ocr = await provider.transcribe_image(b"pngbytes", "Read text")
    assert ocr == "Transcribed text"
    assert calls[2]["input"][1]["type"] == "image"


@pytest.mark.asyncio
async def test_gemini_embedding_provider_batches_and_normalizes():
    import math
    from types import SimpleNamespace

    from app.providers.embeddings.gemini import GeminiEmbeddingProvider

    batches: list[list[str]] = []

    class _FakeModels:
        async def embed_content(self, *, model, contents, config):
            batches.append(list(contents))
            return SimpleNamespace(
                embeddings=[SimpleNamespace(values=[3.0, 4.0, 0.0]) for _ in contents]
            )

    provider = GeminiEmbeddingProvider(
        api_key="test-key", model="gemini-embedding-2", dimension=4
    )
    provider._client = SimpleNamespace(aio=SimpleNamespace(models=_FakeModels()))

    vecs = await provider.embed([f"doc {i}" for i in range(70)])
    assert len(vecs) == 70
    assert [len(b) for b in batches] == [64, 6]
    assert len(vecs[0]) == 4
    assert math.isclose(sum(x * x for x in vecs[0]), 1.0, rel_tol=1e-6)


@pytest.mark.asyncio
async def test_openai_compatible_stream_emits_keepalive_for_reasoning_chunks():
    from types import SimpleNamespace

    async def _fake_stream():
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=None, model_extra={"reasoning_content": "step 1"}))])
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="Hello ", model_extra={}))])
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="world", model_extra={}))])

    class _FakeCompletions:
        async def create(self, **kwargs):
            return _fake_stream()

    provider = OpenAICompatibleProvider(
        api_key="test-key", base_url="https://example.com/v1", model="hy4-flash", name="test"
    )
    provider._client = SimpleNamespace(chat=SimpleNamespace(completions=_FakeCompletions()))

    chunks = [tok async for tok in provider.stream([{"role": "user", "content": "Hi"}])]
    assert chunks == ["", "Hello ", "world"]
    assert await provider.complete_text([{"role": "user", "content": "Hi"}]) == "Hello world"


@pytest.mark.asyncio
async def test_stream_with_retry_tolerates_reasoning_keepalives_past_first_token_deadline(monkeypatch):
    import asyncio

    from app.routers import chat as chat_router

    monkeypatch.setattr(chat_router.settings, "llm_first_token_seconds", 0.05)
    monkeypatch.setattr(chat_router.settings, "llm_idle_seconds", 0.1)
    monkeypatch.setattr(chat_router.settings, "llm_timeout_seconds", 0.5)

    class _ReasoningProvider:
        async def stream(self, messages, **kwargs):
            # Each thinking chunk arrives before first-token deadline, spanning >0.05s total
            for _ in range(4):
                await asyncio.sleep(0.025)
                yield ""
            yield "Final answer"

    tokens = [
        tok async for tok in chat_router.stream_with_retry(
            _ReasoningProvider(), [{"role": "user", "content": "Q"}], "conv-1"
        )
    ]
    assert tokens == ["Final answer"]

    class _SilentProvider:
        def __init__(self):
            self.calls = 0

        async def stream(self, messages, **kwargs):
            self.calls += 1
            await asyncio.sleep(0.2)
            yield "too late"

    silent = _SilentProvider()
    with pytest.raises(TimeoutError):
        async for _ in chat_router.stream_with_retry(silent, [{"role": "user", "content": "Q"}], "conv-2"):
            pass
    assert silent.calls == 2


@pytest.mark.asyncio
async def test_model_config_encryption_context_override_and_discovery(monkeypatch):
    from types import SimpleNamespace

    from app.providers.llm import get_fast_llm_provider, get_llm_provider, get_vision_provider
    from app.services.model_config import (
        RuntimeLLMConfig,
        active_chat_model,
        apply_llm_config,
        decrypt_secret,
        discover_models,
        encrypt_secret,
        mask_secret,
    )

    secret = "sk-test-1234567890abcdef"
    enc = encrypt_secret(secret)
    assert enc != secret
    assert secret not in enc
    assert decrypt_secret(enc) == secret
    assert mask_secret(secret) == "sk-t…cdef"

    cfg = RuntimeLLMConfig(
        provider="openai",
        chat_model="gpt-4.1",
        fast_model="gpt-4.1-mini",
        vision_model="gpt-4.1",
        api_key=secret,
    )
    async with apply_llm_config(cfg):
        assert active_chat_model() == "gpt-4.1"
        assert get_llm_provider().name == "openai"
        assert get_fast_llm_provider().name == "openai-fast"
        assert get_vision_provider().name == "openai-vision"

    class _FakeHttpClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, headers=None):
            return SimpleNamespace(
                status_code=200,
                raise_for_status=lambda: None,
                json=lambda: {
                    "data": [
                        {"id": "gpt-4.1"},
                        {"id": "gpt-4o-mini"},
                        {"id": "text-embedding-3-small"},
                    ]
                },
            )

    monkeypatch.setattr("app.services.model_config.httpx.AsyncClient", _FakeHttpClient)
    models = await discover_models("openai", api_key=secret)
    assert models == ["gpt-4.1", "gpt-4o-mini"]


@pytest.mark.asyncio
async def test_openai_compatible_complete_json_falls_back_when_json_object_rejected():
    from types import SimpleNamespace

    import httpx
    from app.providers.llm.openai import _JSON_MODE_UNSUPPORTED, OpenAICompatibleProvider
    from openai import BadRequestError

    _JSON_MODE_UNSUPPORTED.clear()
    seen_kwargs: list[dict] = []

    class _FakeCompletions:
        async def create(self, **kwargs):
            seen_kwargs.append(kwargs)
            if kwargs.get("response_format") == {"type": "json_object"}:
                req = httpx.Request("POST", "https://opencode.ai/inference/go/openai/v1/chat/completions")
                resp = httpx.Response(400, request=req)
                raise BadRequestError(
                    "`response_format.type` 'json_object' is not supported.",
                    response=resp,
                    body=None,
                )
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content='Here is the summary:\n{"tldr": "Works cleanly.", "key_points": []}'
                        )
                    )
                ]
            )

    provider = OpenAICompatibleProvider(
        api_key="test-key",
        base_url="https://opencode.ai/inference/go/openai/v1",
        model="glm-5.3-flash",
        name="opencode-go",
    )
    provider._client = SimpleNamespace(chat=SimpleNamespace(completions=_FakeCompletions()))

    first = await provider.complete_json([{"role": "user", "content": "Summarize"}])
    assert first == {"tldr": "Works cleanly.", "key_points": []}
    assert seen_kwargs[0]["response_format"] == {"type": "json_object"}
    assert "response_format" not in seen_kwargs[1]

    # Second call should skip the guaranteed 400 response_format attempt directly.
    second = await provider.complete_json([{"role": "user", "content": "Compare"}])
    assert second == {"tldr": "Works cleanly.", "key_points": []}
    assert len(seen_kwargs) == 3
    assert "response_format" not in seen_kwargs[2]
    _JSON_MODE_UNSUPPORTED.clear()


@pytest.mark.asyncio
async def test_fallback_llm_provider_fails_over_on_rate_limit():
    from app.providers.llm.base import FallbackLLMProvider, LLMProvider

    class _RateLimited(LLMProvider):
        name = "opencode-go"

        async def stream(self, messages, **kwargs):
            raise RuntimeError("Error code: 429 - OpenCode Go usage limit reached")
            yield ""  # pragma: no cover

        async def complete_json(self, messages, schema=None, **kwargs):
            raise RuntimeError("RateLimitError: 429")

    class _Working(LLMProvider):
        name = "opencode-go"

        async def stream(self, messages, **kwargs):
            yield "HEADLINE: OK\n\nRecovered cleanly."

        async def complete_json(self, messages, schema=None, **kwargs):
            return {"ok": True}

    wrapped = FallbackLLMProvider([("m1-exhausted", _RateLimited()), ("m2-free", _Working())])
    tokens = [tok async for tok in wrapped.stream([{"role": "user", "content": "hi"}])]
    assert "Recovered cleanly." in "".join(tokens)
    assert wrapped.active_model == "m2-free"

    data = await wrapped.complete_json([{"role": "user", "content": "hi"}])
    assert data == {"ok": True}
    assert wrapped.active_model == "m2-free"


@pytest.mark.asyncio
async def test_local_embedding_stems_improve_morphological_similarity():
    from app.providers.embeddings.local import LocalEmbeddingProvider

    emb = LocalEmbeddingProvider(dimension=1536)
    vecs = await emb.embed([
        "termination of contract obligations",
        "terminating contractual obligation",
        "unrelated weather forecast for tomorrow",
    ])
    sim_related = sum(a * b for a, b in zip(vecs[0], vecs[1]))
    sim_unrelated = sum(a * b for a, b in zip(vecs[0], vecs[2]))
    assert sim_related > sim_unrelated + 0.10
