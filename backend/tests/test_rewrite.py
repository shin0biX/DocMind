import pytest
from app.providers.llm import get_fast_llm_provider
from app.providers.llm.base import LLMProvider
from app.providers.llm.fake import FakeLLMProvider
from app.services.rewrite import rewrite_question


class _StubLLM(LLMProvider):
    def __init__(self, reply: str | None = None, fail: Exception | None = None) -> None:
        self._reply = reply or ""
        self._fail = fail
        self.seen_messages: list[dict] = []
        self.seen_kwargs: dict = {}

    @property
    def name(self) -> str:
        return "stub-fast"

    async def stream(self, messages: list[dict], **kwargs):
        self.seen_messages = messages
        self.seen_kwargs = kwargs
        if self._fail is not None:
            raise self._fail
        yield self._reply

    async def complete_json(self, messages: list[dict], schema: dict | None = None, **kwargs) -> dict:
        return {}


@pytest.mark.asyncio
async def test_rewrite_skips_when_history_empty():
    stub = _StubLLM(reply="Should not be used")
    question, prompt_tokens, completion_tokens = await rewrite_question("What is the total?", [], stub)
    assert question == "What is the total?"
    assert prompt_tokens == 0
    assert completion_tokens == 0
    assert stub.seen_messages == []


@pytest.mark.asyncio
async def test_rewrite_skips_fake_provider():
    history = [{"role": "user", "content": "What is a BST?"}, {"role": "assistant", "content": "A tree."}]
    question, prompt_tokens, completion_tokens = await rewrite_question(
        "What are its advantages?", history, FakeLLMProvider()
    )
    assert question == "What are its advantages?"
    assert (prompt_tokens, completion_tokens) == (0, 0)


@pytest.mark.asyncio
async def test_rewrite_uses_last_four_turns_and_cleans_output():
    history = [
        {"role": "user", "content": f"Turn {i}"} if i % 2 == 0 else {"role": "assistant", "content": f"Reply {i}"}
        for i in range(12)
    ]
    stub = _StubLLM(reply='```text\n"What are the advantages of a Binary Search Tree?"\n```')
    question, prompt_tokens, completion_tokens = await rewrite_question(
        "What are its advantages?", history, stub
    )
    assert question == "What are the advantages of a Binary Search Tree?"
    assert prompt_tokens > 0 and completion_tokens > 0
    assert stub.seen_kwargs.get("temperature") == 0
    # 1 system + 8 recent history messages + 1 current user question = 10
    assert len(stub.seen_messages) == 10
    assert stub.seen_messages[1]["content"] == "Turn 4"


@pytest.mark.asyncio
async def test_rewrite_falls_back_on_error_or_runaway_reply():
    history = [{"role": "user", "content": "Invoice #1"}, {"role": "assistant", "content": "$100"}]
    failing = _StubLLM(fail=RuntimeError("network error"))
    q1, p1, c1 = await rewrite_question("When is it due?", history, failing)
    assert q1 == "When is it due?"
    assert (p1, c1) == (0, 0)

    runaway = _StubLLM(reply="x " * 300)
    q2, _, _ = await rewrite_question("When is it due?", history, runaway)
    assert q2 == "When is it due?"


def test_get_fast_llm_provider_uses_fast_model(monkeypatch):
    from app.providers.llm import _provider_for
    from app.providers.llm import settings as llm_settings

    monkeypatch.setattr(llm_settings, "llm_provider", "fake")
    assert get_fast_llm_provider().name == "fake"

    monkeypatch.setattr(llm_settings, "llm_provider", "openai")
    monkeypatch.setattr(llm_settings, "openai_api_key", "sk-test")
    monkeypatch.setattr(llm_settings, "llm_model_fast", "fast-model-x")
    fast = get_fast_llm_provider()
    assert fast.name == "openai-fast"
    assert getattr(fast, "_model", None) == "fast-model-x"
    assert _provider_for("chat-model").name == "openai"
