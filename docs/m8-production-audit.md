# Recto — M8 Production Audit

**Scope:** the repository as of M7 (`4238348`) — FastAPI lifecycle and middleware, auth dependencies, Postgres models/migrations, pgvector retrieval, Redis, the `arq` worker, ingestion/parsing/OCR/preview, chat/SSE, guest and account lifecycle, storage intents, frontend streaming, Docker/Compose, CI and scripts.

**Method:** static inspection of every finding's call path, then reproduction with a focused test or a live command before any fix. M7 gold labels, benchmark reports and the production reranker default are frozen and were not touched.

**Environment for M8:** local PostgreSQL (`pg_isready` OK), local Redis (`PONG`), Python 3.12 with `uv`. **Docker is not installed** on this host, so the Compose/TLS path is `blocked`, not `verified`.

**Status legend:** `confirmed` = reproduced against current code; `risk` = plausible from code but not reproduced; `fixed` = remediated in M8 with a regression test.

---

## Findings

| ID | Severity | Component | Status | Blocks production |
|---|---|---|---|---|
| M8-01 | High | Worker / ingestion idempotency | confirmed → fixed | yes |
| M8-02 | High | Rate limiting behind reverse proxy | confirmed → fixed | yes |
| M8-03 | High | Health/readiness semantics | confirmed → fixed | yes |
| M8-04 | High | Observability (no metrics) | confirmed → fixed | yes |
| M8-05 | Medium | Budget enforcement under concurrency | confirmed → accepted limitation | no |
| M8-06 | Medium | Cross-process resource bounds; preview lock growth | confirmed → partly fixed | no |
| M8-07 | Medium | Production configuration validation | confirmed → fixed | yes |
| M8-08 | Medium | SSE cancellation / persistence | confirmed (behaviour) → documented | no |
| M8-09 | Medium | Backup coverage, RPO/RTO, restore drill | confirmed → fixed (drill run) | yes |
| M8-10 | Low | Redis connection churn in progress publishing | confirmed → fixed | no |
| M8-11 | Low | Compose restart/limits/log/stop hardening | confirmed → fixed (config only) | no |
| M8-12 | Low | Migration ordering with replicated API | risk → documented | no |
| M8-13 | Info | Verified-good areas | verified | — |

---

### M8-01 — Duplicate or concurrent ingestion is not idempotent, and a crashed job strands the document

- **Severity:** High
- **Component:** `backend/app/worker.py::process_document`, `backend/app/routers/documents.py` (`reprocess`), `arq` settings
- **Evidence:** `process_document` loads the document with no lock and immediately deletes all `pages`/`chunks`, then rebuilds them. `WorkerSettings.max_tries=3`, `retry_jobs=True`, `max_jobs=4`. Nothing prevents a second delivery (arq retry after a timeout, `reprocess` clicked while a job is running, or two worker replicas) from entering the same function. Status writes (`_set_status`) are unconditional `UPDATE`s, so a stale worker can move a document *back* to `parsing` after a newer run finished. `documents` has no `updated_at`, so a job that dies mid-run leaves `parsing` forever and there is no way to find it.
- **Impact:** two runs interleave on the same rows: `DELETE`/`INSERT` races produce duplicate chunks, `StaleDataError` on a deleted document, or FK failures; a reprocess during ingest can erase a `ready` document's chunks. A worker crash silently stalls ingestion with no operator recovery path.
- **Remediation:** a database-backed processing lease (`processing_token`, `processing_started_at`, migration `0011`). Acquisition is a single compare-and-set `UPDATE`; every status write is guarded by the token; a second delivery exits immediately; a lease older than `DOCUMENT_PROCESSING_STALE_SECONDS` can be taken over. Add `scripts/recover_stale_jobs.py` (dry-run by default) to list and re-enqueue stranded documents.
- **Regression tests:** `test_m8_reliability.py` — duplicate delivery runs once, a failed/stale lease is recoverable, a deleted document is not resurrected, recovery dry-run finds stuck rows.

### M8-02 — Behind the reverse proxy every user shares one rate-limit bucket

- **Severity:** High
- **Component:** `backend/app/main.py::rate_limit_middleware`, `frontend/nginx.conf`, `backend/Dockerfile` CMD
- **Evidence:** the middleware only unwraps `X-Forwarded-For` when `request.client.host` is `127.0.0.1`/`::1`. In Compose the API's peer is the nginx container's bridge address, and `uvicorn --proxy-headers` trusts only loopback by default, so `request.client.host` is the *proxy* IP. `client_identifiers` therefore computes `ip:<proxy>` for every request in the deployment.
- **Impact:** the per-IP limit (`RATE_LIMIT_PER_MIN=300`) becomes a single global bucket. One busy or hostile client returns `429` for the entire product, including unrelated tenants. The limiter still fails open on Redis errors, so this is an availability bug, not a safety one.
- **Remediation:** `TRUSTED_PROXY_CIDRS` config (default loopback only) and CIDR-aware unwrapping with `ipaddress`; Compose sets the private Docker ranges. The leftmost untrusted address in the forwarded chain is used, so a client cannot spoof its way into a fresh bucket.
- **Regression tests:** `test_m8_operations.py` — untrusted peer ignores `X-Forwarded-For`, trusted peer uses it, spoofed leading entry is ignored when the proxy appends.

### M8-03 — Readiness conflates "Redis is down" with "not ready", and never checks the worker

- **Severity:** High
- **Component:** `backend/app/main.py::readyz`, `worker.py`
- **Evidence:** `/readyz` returns `503` unless Postgres, Redis **and** storage all answer. Rate limiting and the summary cache both fail open by design, and chat works without Redis, so a Redis outage currently removes a functioning API from the load balancer. There is no liveness signal from the worker at all, even though every ingest depends on it.
- **Impact:** avoidable full outages during a Redis blip; and, worse, a dead worker is invisible — documents sit in `uploaded` forever while `/readyz` reports `ready`.
- **Remediation:** `/healthz` stays a pure liveness probe. `/readyz` reports per-dependency status and returns `200` with `status: degraded` when only non-critical dependencies are down (Redis, worker) while still returning `503` when Postgres or storage fail. The worker writes a `worker:heartbeat` key (TTL bounded) on a cron and after each job; readiness reports its age. `/readyz?strict=1` keeps the old all-or-nothing behaviour for orchestrators that want it.
- **Regression tests:** `test_m8_operations.py` — Redis down → 200 `degraded`; storage down → 503; missing heartbeat → worker `stale`; strict mode → 503.

### M8-04 — No operational metrics

- **Severity:** High
- **Component:** `backend/app/main.py`, `worker.py`
- **Evidence:** `docs/production-readiness.md` lists `/metrics` as missing; only `X-Request-ID` structured logs exist. There is no request count, error rate, latency histogram, queue depth, job success/failure counter, or provider error counter.
- **Impact:** an operator cannot answer "is ingest failing?", "what is p95 latency?", "is the queue growing?" without reading logs line by line.
- **Remediation:** dependency-free Prometheus text endpoint `/metrics`: bounded-cardinality request counters/latency histogram keyed by route template + method + status class, job outcomes by function, ingestion stage durations, queue depth (`arq:queue`), stale-document gauge, storage intent gauge, provider error counter. `METRICS_TOKEN` gates the endpoint when set.
- **Regression tests:** `test_m8_operations.py` — request/status/latency series appear, unknown paths collapse to one label, token gate returns 401/404.

### M8-05 — Budget enforcement is check-then-spend

- **Severity:** Medium
- **Component:** `backend/app/services/budget.py`, `routers/chat.py`
- **Evidence:** `enforce_cap` sums the ledger, compares to the cap, then the request generates and writes usage afterwards. Two concurrent chats at 99% of the cap both pass and both spend.
- **Impact:** the daily cap can be exceeded by at most the cost of the requests already in flight when the check ran. It cannot be exceeded without bound.
- **Remediation:** documented as an accepted limitation for M8 (a strict reservation ledger would add a write and a lock to the hot path and still not bound a provider call that outlives its reservation). The ledger remains the authoritative record; `GET /usage` reports actual spend. A regression test pins that concurrency is detected (both requests recorded, cap reflected) and that a new request is rejected once spend is at the cap.
- **Blocks production:** no.

### M8-06 — Concurrency limits are per process; the preview lock registry is unbounded

- **Severity:** Medium
- **Component:** `routers/documents.py` (`_PREVIEW_SEMAPHORE`, `_ARCHIVE_SEMAPHORE`, `_PREVIEW_LOCKS`), `worker.py` (`_ARCHIVE_SEMAPHORE`)
- **Evidence:** all three are `asyncio` primitives. With `max_jobs=4` per worker process they bound one process only; two API replicas allow 4 concurrent LibreOffice conversions. `_PREVIEW_LOCKS` keeps one `asyncio.Lock` per document id for the process lifetime (R-11 residual).
- **Impact:** CPU oversubscription scales with replica count; slow memory growth in long-lived API processes.
- **Remediation:** `_PREVIEW_LOCKS` becomes a `WeakValueDictionary`; the cross-process limit is documented as a deployment invariant (one API replica per host, or move conversion to the worker) rather than silently implied. No distributed lock is introduced because a global semaphore is not required for correctness.
- **Regression tests:** `test_m8_operations.py` — lock registry releases entries after use.

### M8-07 — Production config accepts unsafe combinations

- **Severity:** Medium
- **Component:** `backend/app/config.py`
- **Evidence:** `_check_production_safety` validates only the JWT placeholder and CORS `*`. `DEBUG=true` is accepted in production; `COOKIE_SECURE=false` is accepted, so the refresh cookie travels over plain HTTP; an empty `CORS_ORIGINS` is accepted.
- **Impact:** a production misconfiguration silently degrades auth and CORS rather than failing at boot.
- **Remediation:** production validators reject `DEBUG=true`, `COOKIE_SECURE=false` and an empty CORS list, each with an explicit message; `ENVIRONMENT=production` also rejects a non-`local`/`s3` storage backend value (already a `Literal`) and a sub-32-character JWT secret.
- **Regression tests:** `test_m8_operations.py` — each invalid combination raises; the safe production config constructs.

### M8-08 — A disconnected client persists no message but still records spend

- **Severity:** Medium
- **Component:** `routers/chat.py::persist`, `with_sse_heartbeats`
- **Evidence:** user and assistant messages are written together in `persist`, after the answer is complete. Cancelling the stream skips `persist` entirely; `record_usage` may already have written a `chat` or `verify` row.
- **Impact:** no half-written or "completed-looking" message can be created — which is the guarantee that matters — but the ledger and the conversation diverge: spend is recorded with no transcript. The frontend reload correctly shows nothing.
- **Remediation:** documented and pinned by a test: cancelling mid-stream leaves zero messages, no assistant row, and never a partial answer; the usage row explains the charge. Retrying produces exactly one user/assistant pair.
- **Blocks production:** no.

### M8-09 — Backup skips object storage and has never been restored in this cycle

- **Severity:** Medium
- **Component:** `scripts/backup.sh`, `scripts/restore.sh`
- **Evidence:** with `STORAGE_BACKEND=s3` the script dumps the database only and prints a warning; there is no documented RPO/RTO, no scheduled run, and no restore drill after M4.
- **Impact:** an S3 deployment has no file recovery path in the repository; an untested restore is not a recovery plan.
- **Remediation:** run the documented drill locally (backup → restore into a scratch database → row/vector/file checks → authenticated retrieval against restored data), record the result and measured timings, and state RPO/RTO plus the S3 requirement explicitly in `docs/m8-backup-restore.md`.

### M8-10 — Progress publishing opens a new Redis connection per event

- **Severity:** Low
- **Component:** `worker.py::_publish`, `_publish_bank`
- **Evidence:** each call constructs `Redis.from_url(...)`, publishes, and closes. A single ingest publishes six status events; a 20-question bank publishes 21.
- **Impact:** connection churn and latency on every stage transition, and a Redis outage is swallowed without any log line.
- **Remediation:** use the pooled client from `services.ratelimit.shared_redis()` and log publish failures at debug level.

### M8-11 — Compose has no restart, resource, log-rotation or stop policy

- **Severity:** Low
- **Component:** `docker-compose.yml`
- **Evidence:** no `restart:`, no `init:`, no `stop_grace_period`, no `mem_limit`/`cpus`, no `logging` options, no `security_opt`. The API health check uses `/readyz`, which (before M8-03) fails when Redis blips.
- **Impact:** a crashed container stays down; a runaway conversion can consume the host; logs grow without bound; `SIGTERM` can kill a job mid-write.
- **Remediation:** add restart policies, `init: true`, `no-new-privileges`, mem/cpu limits for api/worker, json-file log rotation, `stop_grace_period`, and a worker health check driven by the new heartbeat. Containers already run non-root for the API (uid 10001); the nginx image remains root-master for port 80 and is documented.

### M8-12 — Migrations run on API boot

- **Severity:** Low
- **Component:** `backend/Dockerfile` CMD
- **Evidence:** `alembic upgrade head && uvicorn ...`. Two API replicas starting together race the same migration.
- **Impact:** with a single API replica (the documented topology) this is safe and keeps deployment simple; with replicas it can fail one boot.
- **Remediation:** documented as a deployment invariant: run migrations once (the `api` container) before scaling, or move to a one-shot `migrate` service. Not changed in M8 to avoid altering the deploy contract without an environment to verify it.

### M8-13 — Verified-good areas (re-checked, no action)

- Storage intents are committed before the object is written and removed in the same transaction as the row (M4) — re-read and exercised by the existing 14 M4 tests.
- Tenant visibility is centralized (`services/visibility.py`) and every route is classified in CI (M5).
- Cancellation does not produce a partial assistant message (M8-08 test).
- Unknown model pricing stays `NULL` and is never coerced to `0.0` (`budget.compute_cost`).
- The production reranker default remains `none` (lexical/MMR); the cross-encoder was not enabled.

---

## Remediation order

1. **Security/availability first:** M8-02 (rate-limit identity), M8-03 (readiness semantics), M8-07 (config validation) — small, isolated, testable without infrastructure.
2. **Reliability:** M8-01 (processing lease + recovery), M8-10 (publish pooling), M8-06 (lock registry).
3. **Visibility:** M8-04 (`/metrics`, worker heartbeat).
4. **Recovery and deployment:** M8-09 (restore drill), M8-11 (Compose policy), M8-12 (documented invariant).
5. **Evidence:** API-mode end-to-end run and re-run of the full suite; consolidated reports.

## Not in scope for M8

- Changing retrieval, verification, decomposition or abstention behaviour, or the M7 baselines.
- Enabling the cross-encoder reranker in production.
- Cloud embedding benchmarks (no `OPENAI_API_KEY`/`GEMINI_API_KEY`).
- Compose/TLS execution (no Docker on this host) — must stay `blocked`.
