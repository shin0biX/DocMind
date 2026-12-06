# Recto — M8 API-Mode End-to-End Report

**Question this answers:** does the *real application request path* preserve the citation and grounding guarantees that M7 measured offline?

**Method:** a live `uvicorn` API and a live `arq` worker on this machine, real PostgreSQL/Redis, real provider configuration from `.env` (`LLM_PROVIDER=opencode-go`, `LLM_MODEL_CHAT=iceman-contributor-free`, `EMBEDDING_PROVIDER=local`, `RERANKER=none`). The harness is `scripts/m8_api_e2e.py`; raw output is `evals/reports/m8-api-e2e.json`.

**This is not comparable to the M7 offline numbers.** It is a 9-question stratified subset over three multi-format documents, answered by a live model, and it measures the HTTP path — including upload, background ingestion, SSE framing, persistence and deletion — rather than the in-process retrieval service.

---

## 1. Run definition

| Item | Value |
|---|---|
| Documents | `enterprise_ops_manual.pdf` (10 pages, 5 chunks), `security_policy_guide.docx` (1 virtual page, 3 chunks), `quarterly_ops_budget.xlsx` (1 page, 2 chunks) |
| Questions | 9 answerable (frozen M7 ids `m7_05…m7_29`) + 2 unanswerable |
| Provider | `opencode-go` / `iceman-contributor-free`; local hashed embeddings |
| Started | 2026-12-06T19:36:03Z, wall 173.4 s |
| Ingestion | all 3 documents reached `ready` (1.05–2.06 s each) through the worker queue |

## 2. Results

| Metric | Value |
|---|---|
| Hit@5 / Hit@10 | **1.000 / 1.000** |
| MRR | **0.870** |
| Citation validity (valid markers ÷ emitted markers) | **1.000** |
| Cited quote verified against the cited page | **1.000** |
| Citations carrying bounding boxes | 0.385 |
| Supported claims | **0.758** |
| Fully grounded questions | 4 of 9 |
| Abstention accuracy (2 unanswerable) | **1.000** |
| False answer rate | **0.000** |
| Median answer latency | **13.5 s** |

Per-question detail:

| id | type | gold pages | answer status | fully grounded | citations | latency |
|---|---|---|---|---|---|---|
| m7_05 | adversarial false support | [1] | supported | yes | 1 | 11.2 s |
| m7_06 | table | [1] | supported | yes | 1 | 10.5 s |
| m7_07 | conditional | [1] | supported | yes | 2 | 19.8 s |
| m7_09 | multi-part | [1] | partial | no | 1 | 13.5 s |
| m7_10 | comparison | [1] | partial | no | 2 | 29.9 s |
| m7_15 | multi-part | [3, 9] | partial | no | 2 | 11.3 s |
| m7_16 | cross-boundary | [5, 6] | supported | yes | 1 | 9.7 s |
| m7_17 | entity trap | [7] | partial | no | 2 | 25.9 s |
| m7_29 | two-part | [1] | partial | no | 1 | 28.8 s |
| abstain (manual) | unanswerable | — | not_answerable | — | 0 | 6.3 s |
| abstain (policy) | unanswerable | — | not_answerable | — | 0 | 1.8 s |

## 3. Assertions that held

- **Not searchable before ingest:** an immediate chat after upload abstained with zero citations; the document became searchable only after the worker finished.
- **Failed ingest is not “ready”:** the deterministic test (`test_upload_survives_a_worker_failure_without_looking_indexed`) injects a parser exception and asserts `failed`, a readable error, zero chunks, and an abstaining chat.
- **Citations resolve to real data:** every citation’s `document_id` matched the uploaded document, every `page_start` was within the document’s page count, and every `chunk_id` existed in Postgres and belonged to that document.
- **Marker integrity survives SSE:** `citation_validity = 1.0` — no invalid markers survived streaming, so the persisted answer contains only markers that resolve.
- **Persistence matches the stream:** reloading `/conversations/{id}/messages` returned exactly one user and one assistant message; the assistant content equals the concatenated token stream and carries the same citations and grounding.
- **Cancellation:** a mid-stream disconnect persists zero messages (regression test), so a broken connection cannot leave a completed-looking partial answer.
- **Deletion:** all three documents returned `200`, then `404`; chunk rows are gone. The conversation remains readable (it is a separate owned resource).
- **Multi-part honesty:** five of nine answers were `partial` and `fully_grounded=false`; no partial answer was reported as fully grounded.

## 4. Interpretation and limits

- **`citations_with_bboxes = 0.385` is expected, not a regression.** Bounding boxes come from PDF word geometry or OCR. DOCX/XLSX use virtual pages with no boxes. Every PDF citation in this run carried boxes; virtual-page citations carry page + character range instead.
- **Supported claims 0.758** reflects the live model's phrasing, not a citation failure: every claim that cited a source had a valid marker and a verified quote, but some sentences were judged partial by hybrid entailment. That is the intended behaviour — partial stays visible and is not counted as fully grounded.
- **One provider, one run.** Free-tier latency is variable (1.8–29.9 s). Repeating the run would change latency and possibly the partial/supported split. The retrieval, citation and persistence invariants are deterministic; answer wording is not.
- **Not tested live:** paid cloud embeddings, Anthropic/OpenAI/Gemini providers, concurrent clients during the run, provider outage during generation, and an interrupted backend process mid-stream. Those are reported as untested rather than inferred.

## 5. How to reproduce

```bash
# API + worker
PYTHONPATH=backend .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
PYTHONPATH=backend .venv/bin/arq app.worker.WorkerSettings

# driver
PYTHONPATH=backend uv run python scripts/m8_api_e2e.py --limit 3
```

The script registers a throwaway account, uploads, waits for `ready`, asks, verifies citations against stored pages, reloads the conversation, deletes the documents and the account, and writes `evals/reports/m8-api-e2e.json`.
