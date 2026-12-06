# Recto — M8 Reliability Report

**Scope:** concurrency, idempotency, worker/ingestion failure behaviour, SSE cancellation, and the consistency model after the M8 changes.

**Environment:** local PostgreSQL 18, local Redis 7, Python 3.12, a real `arq` worker and a real `uvicorn` API. Docker is unavailable, so container restart semantics were verified by configuration review only (see `docs/m8-operations-runbook.md`).

---

## 1. Consistency model after M8

| Operation | Idempotency key / boundary | Guarantee |
|---|---|---|
| Upload | unique `(user_id, file_hash)`; `storage_gc` intent committed before the object write | The object is either referenced by a row or queued for deletion. A concurrent duplicate returns the winner's row. |
| Ingest | per-document lease (`processing_token` + `processing_started_at`) held in `documents` | Exactly one run mutates pages/chunks at a time. A duplicate delivery is a no-op. Every status write is conditional on still owning the lease. |
| Ingest retry after crash | lease age > `DOCUMENT_PROCESSING_STALE_SECONDS` | The next delivery — or `scripts/recover_stale_jobs.py` — takes over instead of being blocked forever. |
| Delete | row lock in the delete transaction; intents committed with the row removal | Row and object are removed together, or both remain and the drainer retries. |
| Reprocess | 409 while a live lease exists | A reprocess cannot reset a document that is mid-ingest (which previously left it reporting `uploaded` with no run). |
| Chat | none (each request is a new answer) | A cancelled request persists nothing; a completed one persists exactly one user/assistant pair. |
| Question bank | bank row, answered per item | Re-delivery re-answers items but cannot cross tenants (owner comes from `bank.user_id`). |

There is no distributed lock beyond a single conditional `UPDATE`/`SELECT … FOR UPDATE`. Every guard is a database constraint or a guarded write, so it holds across worker replicas and API replicas.

## 2. What was reproduced before the fix

- `process_document` loaded the document and immediately deleted pages/chunks with no lock. `arq` is configured with `max_jobs=4`, `max_tries=3`, `retry_jobs=True`, and `documents` had no `updated_at` and no lease.
- Consequence: a retry, a reprocess click, or a second worker replica could run two rebuilds over the same rows; a crashed run left `parsing` forever with no way to find it. The live database contained 8 such rows when `recover_stale_jobs.py` was first run (dry-run), confirming the failure is reachable, not theoretical.

## 3. Regression tests

`backend/tests/test_m8_reliability.py` (8 tests, all passing):

| Test | Asserts |
|---|---|
| `test_live_lease_blocks_a_duplicate_delivery` | A live lease leaves status, token and chunk count untouched; no progress event is published. |
| `test_stale_lease_is_taken_over` | A lease older than the threshold is reclaimed; the document reaches `ready` and releases the lease. |
| `test_rerun_is_idempotent` | Running ingest twice produces the same chunk count and one page row (no duplication). |
| `test_status_write_from_a_foreign_lease_is_rejected` | A write with a token that does not own the row raises `LeaseLost` and changes nothing. |
| `test_processing_a_deleted_document_is_a_noop` | A deleted row is not resurrected and the job does not raise. |
| `test_stale_job_recovery_dry_run_then_apply` | The operator script finds the row without changing it, then clears the lease, re-enqueues, and the document reaches `ready`. |
| `test_reprocess_returns_409_while_a_run_holds_the_lease` | 409 with `document_processing`; accepted again once the lease is stale. |
| `test_cancelled_stream_persists_no_partial_message` | Closing the response iterator mid-answer persists zero messages (no partial or completed-looking row). |

`backend/tests/test_m8_api_e2e.py` covers worker failure: a parse exception leaves `status=failed`, a readable error, zero chunks, and chat abstains.

## 4. Live verification

- Started the API and a real `arq` worker; `/readyz` reported `worker: ok` with `worker_heartbeat_age_seconds: 0.5`.
- The worker picked up long-delayed jobs from the queue (`delayed=16819.85s`) — evidence that queue redelivery does occur in practice.
- `PYTHONPATH=backend uv run python scripts/recover_stale_jobs.py --stale-seconds 900` (dry run) reported **8 stranded documents**, all in `parsing` with leases 1026–1027 s old, all belonging to test accounts. `--apply` was not run against those rows because their objects are test residue with no file; the apply path is covered by the regression test above.

## 5. Worker and ingestion behaviour

| Case | Behaviour | Evidence |
|---|---|---|
| Parser timeout | Child process killed; `failed` with `parse_timeout`; not retried | M3 tests (`test_m3.py`) still pass |
| Permanent rejection (`DocumentRejected`) | `failed` with the stable code, no retry | M3 tests |
| Missing Tesseract | OCR disabled path leaves `is_scanned`; vision fallback if configured | M3/M7 tests; not re-run with Tesseract absent in M8 |
| LibreOffice timeout | Process group signalled and reaped; preview absent rather than blocking | M4 tests |
| Provider timeout during embeddings | Provider client timeouts (60 s, 2 retries for OpenAI-compatible) surface as a job failure → `failed` with the exception message | Code inspection; no provider-outage test executed live |
| Redis outage during ingest | Progress publishing fails open (logged at debug); DB transitions continue | `_publish` has no raise path |
| Worker crash mid-ingest | Lease expires → takeover; recovery script can force it | Stale-lease and recovery tests |
| Partial indexing | Chunks and `chunk_count` commit in one transaction; `ready` is written only after that commit | `test_rerun_is_idempotent`, API E2E |
| Duplicate question-bank job | Re-answers items under the bank owner; no cross-tenant write | `test_question_bank_job_only_writes_its_own_tenant` |

## 6. Remaining reliability limits

1. **In-process concurrency bounds.** `_ARCHIVE_SEMAPHORE`, `_PREVIEW_SEMAPHORE` and the worker's archive semaphore bound one process. With N API replicas, up to N×2 simultaneous LibreOffice conversions are possible. Documented as a deployment invariant: one API replica per host, or move conversion to the worker, before scaling out.
2. **Provider outage not load-tested.** Timeouts and retries are code-inspected and unit-tested where they exist, but no live run was performed with a provider deliberately returning 5xx for a sustained period. The circuit breaker listed as missing in `docs/production-readiness.md` is still absent.
3. **Queue durability.** Compose now runs Redis with AOF, so a Redis restart keeps queued jobs. This is configuration-only evidence; it was not exercised in a container.
4. **Long single jobs.** `job_timeout=300` with a 120 s parse deadline leaves headroom, but a large document whose embeddings exceed the job timeout will be retried from scratch. The lease makes the retry safe, not cheap.
5. **Question-bank duplicate cost.** A re-delivered bank job repeats model calls for already-answered items. It is not corrupting, but it spends budget; a status guard is a follow-up.
