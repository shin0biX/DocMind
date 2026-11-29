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
