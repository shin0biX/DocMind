# M9 — Provider and Model Configuration Validation

## Objective

Fail at boot on a configuration that could only fail on the first user request, without turning the app into a catalogue of approved models. A syntactically valid model the provider does not currently serve is a **runtime** condition, not a configuration error, and startup never makes a network request.

The five conditions are kept distinct:

| Condition | Detected by | Surfaced as |
|---|---|---|
| Invalid configuration (empty model, bad URL, missing credential, bad timeout) | `Settings` validation at import | process fails to start with a named field |
| Valid configuration, provider unreachable | runtime connection error | request/job error, readiness reports the provider name only |
| Valid identifier the provider does not expose | provider 404/400 | `_failure_message` explains the model is not available for the key |
| Provider authentication failure | provider 401 | request error; the key is never echoed |
| Temporary provider outage | timeout / 5xx | retry policy per call, SSE `error` + `done` |

## Validation added (`backend/app/config.py`)

**Model identifiers** (`LLM_MODEL_CHAT`, `LLM_MODEL_FAST`, `EMBEDDING_MODEL`, `RERANK_MODEL`, `VISION_MODEL`): stripped, then matched against `^[A-Za-z0-9][A-Za-z0-9._:/@+\-]{0,127}$`. This rejects empty strings, whitespace, prompt text and injection attempts while accepting provider-specific forms (`claude-3-5-sonnet-20241022`, `meta-llama/Llama-3.1-8B`, `models/gemini-1.5-pro`, `qwen2.5:7b`). When the provider is `fake`, model names are optional (the fake provider ignores them) but are still validated if present.

**Credentials**: presence is required per provider (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENCODE_API_KEY` — by provider or embedding choice). A whitespace-only value is normalised to "missing" *before* the check, so a padded empty shell variable cannot start the app in a broken state.

**Embedding dimensions**: `EMBEDDING_DIM` must be 8–8192. For the models whose width is fixed and known (`text-embedding-3-small` 1536, `text-embedding-3-large` 3072, `text-embedding-ada-002` 1536, `text-embedding-004` 768, `gemini-embedding-001` 3072) a mismatch is a boot error, because the pgvector column is created at that width and the failure would otherwise appear as a dimension error during ingest. Unknown models are accepted with whatever dimension the operator sets.

**Fallbacks** (`LLM_FALLBACK_MODELS`): each entry is validated, duplicates are rejected, and an entry that repeats a primary model is rejected (it would never be reached).

**URLs** (`OPENAI_BASE_URL`, `OLLAMA_BASE_URL`, `OPENCODE_BASE_URL`, `ANTHROPIC_BASE_URL`, `GROQ_BASE_URL`, `S3_ENDPOINT_URL`): must be `http(s)` with a host; trailing slashes are normalised so a custom OpenAI-compatible endpoint keeps working. `http://127.0.0.1:11434/v1` is valid (Ollama).

**Timeouts**: all request timeouts and the metrics collection deadline must be positive.

## What is deliberately not done

- **No model existence lookup at startup.** It would add a network dependency to every boot, break offline development, and rate-limit-friendly deployments.
- **No hardcoded allow-list.** Adding a model the provider serves requires no code change.
- **No credential length/format guessing.** A key is opaque; only presence is checked.
- **No secret in messages.** Errors name the *field*, never its value (`test_credentials_are_not_echoed_in_errors`).

## Tests

`backend/tests/test_m9_provider_config.py` — 69 tests: valid configurations, provider-specific identifiers, empty/whitespace/malformed models, missing and whitespace credentials, credential non-echo, fake provider without models, custom endpoints and normalisation, invalid URL shapes, localhost HTTP allowed, non-positive timeouts across seven fields, out-of-range dimensions, known-model dimension mismatch, unknown-model dimension allowed, duplicate/primary-repeating/invalid fallbacks, local reranker needs a model, and a socket-blocking test that proves `Settings` opens no connection.

```
PYTHONPATH=backend uv run pytest -q backend/tests/test_m9_provider_config.py   → 69 passed
```

## Compatibility

Existing configurations keep working: defaults satisfy the new rules, `.env.example` documents them, and the `fake`/`local` development setup is unchanged. The only intentional break is a configuration that was already invalid — an empty model name, a whitespace-only key, a non-http endpoint URL, or a known embedding model with the wrong dimension.
