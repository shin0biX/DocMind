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
