# Recto — M8 Provider Resilience and Cost Controls

**Scope:** every external model call (decomposition, rewrite, embeddings, generation, claim verification), the timeout/retry policy around each, and the budget model. M7's reranker decision is unchanged: production stays `RERANKER=none` (lexical/MMR).

---

## 1. Call-by-call policy (as implemented)

| Call | Timeout | Retries | Failure behaviour | Evidence |
|---|---|---|---|---|
| Question rewrite | `rewrite` timeout via `asyncio.wait_for` (fast model) | none at this layer; provider client retries below | falls back to the original question, records nothing | `services/rewrite.py` |
| Decomposition | `DECOMPOSE_TIMEOUT_SECONDS` (25 s) via `wait_for` | none | `decomposition.status = failed`, single-component fallback, reported in `usage.decomposition` | `services/decomposition.py`, M6 tests |
| Embeddings | provider client timeout 60 s | 2 (`max_retries`) for OpenAI-compatible; batches of 64 | job fails → document `failed`; no partial chunk insert (single transaction) | `providers/embeddings/openai.py`, worker |
| Answer generation (streaming) | first token `LLM_FIRST_TOKEN_SECONDS` (30 s), visible text within `max(LLM_TIMEOUT_SECONDS, first_token)`, idle `LLM_IDLE_SECONDS` (45 s) | one full retry when no visible text was emitted | SSE `error` + `done{ok:false}`; nothing persisted; usage for tokens already spent is recorded | `routers/chat.py::stream_with_retry` |
| Claim verification | `VERIFY_TIMEOUT_SECONDS` (20 s) | none | verdicts become `error` → shown as `UNVERIFIED`, never counted as support | `services/entailment.py`, M2 tests |
| OCR (vision) | provider client timeout; per-page | 1 retry at `OCR_RETRY_DPI` for Tesseract path | page flagged `ocr_failed`, counted on the document | M3/M7 tests |
| LibreOffice conversion | `PREVIEW_TIMEOUT_SECONDS` (90 s) | none | preview absent (204) or cached copy; no request hang | M4 tests |
| Parser | `PARSE_TIMEOUT_SECONDS` (120 s) in a child process | none (permanent) | `failed` with `parse_timeout`, not retried by arq | M3 tests |

Client-level retries: OpenAI-compatible LLM 1 retry in 45 s, Anthropic 2 retries in 60 s, embeddings 2 retries in 60 s. Model fallback (`LLM_FALLBACK_MODELS`) applies on 429 only, before visible output.

## 2. What is deliberately not done

- **No circuit breaker.** A provider outage produces per-request timeouts and retries until it recovers. The app stays responsive (SSE error + `done`), but load on the provider is not shed. This remains a production-readiness gap, not an M8 regression.
- **No retry after partial output.** Once tokens have been shown, a provider failure ends the answer with an error event; retrying would duplicate text or invalidate citations.
- **No reranker change.** The cross-encoder was not enabled; M7 measured unacceptable false abstention on structured tables (26.0% overall, 71.4% on short key-value data).
- **No silent grounding relaxation under fallback.** Fallback only swaps the model; verification thresholds and abstention floors are unchanged.

## 3. Cost accounting

- Every chat, rewrite, summary, extract, embed, verify and decompose call writes a `usage_ledger` row with model, tokens, cost and (where available) latency.
- `compute_cost` returns the price from `prices.json`, or **`None` for an unknown model**. `None` is stored as `NULL` and rendered as `—`; it is never coerced to `0.00`. Cost totals in `/usage` use `coalesce(sum, 0)` only for display of *known* spend.
- Verified live in M7 (60-question run): unknown-model pricing stayed `NULL`; the paid projection was reported separately from the observed `$0.000000` free-tier cost.
- M8 test: `test_unknown_model_price_is_none_not_zero`.

## 4. Budget enforcement

`enforce_cap` sums the trailing 24 hours of ledger spend and compares it with `USER_DAILY_COST_CAP_USD` / `GUEST_DAILY_COST_CAP_USD`, before any LLM or embedding call. A breach is `429 {"code":"budget_exceeded"}`.

**Known limitation (M8-05):** the check is read-then-spend, not a reservation. Two requests that both pass at 99% of the cap will both run and both record spend. The maximum overshoot is bounded by the cost of requests already in flight at the moment of the check — it cannot grow without bound, and no provider call is made after a request has been rejected.

Tests (`backend/tests/test_m8_budget.py`):

- an unknown model price stays `None`;
- spend under the cap passes, at 100% the next request is rejected with `budget_exceeded`;
- the guest cap is lower than the user cap and is applied to guest rows;
- recorded ledger spend is authoritative (`spent_today` equals the sum written).

A strict reservation would need a pre-charge row, a reconciliation step for failed calls, and a lock on the hot path — deliberately not added in M8 because it changes billing semantics and still cannot bound a provider call that outlives its reservation.

## 5. Untested / blocked

| Item | Status |
|---|---|
| Sustained provider 5xx outage | **untested** (no injected live outage) |
| Provider 429 with fallback chain | covered by unit tests; not re-run live in M8 |
| Paid cloud embeddings (`OPENAI_API_KEY`, `GEMINI_API_KEY`) | **blocked** — keys absent |
| Invalid embedding dimensions from a provider | code pads/truncates to `EMBEDDING_DIM`; no provider returns a wrong dimension in tests |
| Rate-limit compliance with provider quotas | **untested** — no sustained load run |
| Multi-worker provider budget races | **accepted limitation** above |

## 6. Live cost observation (M8 API-mode run)

The 11-question live run used `opencode-go` free tier and local embeddings. No billed tokens were observed; `usage.cost_usd` is `NULL` for that model because `prices.json` has no entry, which is the correct representation. The M7 projection for an equivalent run on `gpt-4o-mini` remains the only paid estimate (`$0.0234` for 60 questions) and is a projection, not an observation.
