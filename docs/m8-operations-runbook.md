# Recto — M8 Operations Runbook

Everything an operator needs to tell whether Recto is healthy, what to do when it is not, and which deployment invariants the code assumes.

---

## 1. Topology and invariants

```
browser ── nginx (web container, :80) ── api (:8000) ── postgres
                                          │  └─ redis (rate limit, cache, progress pub/sub, arq queue)
                                          └─ storage (local volume or S3/MinIO)
                                        worker (arq, separate process) ── postgres, redis, storage
```

| Invariant | Why | What breaks if violated |
|---|---|---|
| Migrations run **once** before replicas start | `backend/Dockerfile` runs `alembic upgrade head` in the API command | Two replicas starting together can fail one boot on the same migration |
| One API replica per host **unless** you move conversion to the worker | LibreOffice and archive validation are bounded by in-process semaphores (2 and `ARCHIVE_VALIDATION_CONCURRENCY`) | N replicas allow N× the intended CPU concurrency |
| Worker and API share the storage volume (or bucket) | The API streams files the worker wrote | `404 Document file not found` on every read |
| `TRUSTED_PROXY_CIDRS` includes the proxy network | Rate-limit identity and forwarded headers | One global rate-limit bucket; a single client can 429 the whole deployment |
| `COOKIE_SECURE=true` in production | Refresh cookie is `httpOnly`; it must also be HTTPS-only | The API refuses to boot (M8 validator) |
| Redis has AOF enabled (Compose sets it) | The arq queue lives in Redis | Queued ingest jobs vanish on a Redis restart |

## 2. Health endpoints

| Endpoint | Semantics | Expected |
|---|---|---|
| `GET /healthz` | Liveness only — process accepted a request, no dependency consulted | `200 {"status":"ok"}` |
| `GET /readyz` | Readiness: Postgres + storage are required; Redis and the worker are `degraded` signals | `200` with `status: ready` or `degraded`; `503` only when Postgres or storage fail |
| `GET /readyz?strict=1` | All-or-nothing for orchestrators that want it | `503` if Redis or the worker is down |
| `GET /metrics` | Prometheus text; process-local | `200` text/plain, or `401` when `METRICS_TOKEN` is set and absent |

Example (live, after M8):

```json
{"status":"ready","postgres":"ok","redis":"ok","storage":"ok","worker":"ok",
 "providers":{"llm":"opencode-go","embeddings":"local","reranker":"none"},
 "worker_heartbeat_age_seconds":0.5}
```

`worker` values: `ok` (heartbeat within `WORKER_HEARTBEAT_TTL_SECONDS`), `stale` (key exists but old), `unknown` (Redis unreadable), `error` (Redis call failed).

## 3. Metrics reference

| Metric | Type | Labels | Use |
|---|---|---|---|
| `recto_http_requests_total` | counter | `method`, `route` (template), `status` (`2xx`…`5xx`) | Request volume, error rate |
| `recto_http_request_duration_seconds` | histogram | `method`, `route` | p50/p95 latency per endpoint |
| `recto_http_requests_in_flight` | gauge | — | Saturation |
| `recto_auth_failures_total` | counter | `route` | Credential probing / broken clients |
| `recto_rate_limited_total` | counter | `route` | Abuse, or a too-low `RATE_LIMIT_PER_MIN` |
| `recto_jobs_total` | counter | `job`, `outcome` (`succeeded`, `failed`, `rejected`, `skipped_duplicate`, `lease_lost`, `missing`) | Ingest health |
| `recto_job_duration_seconds` | histogram | `job` | Ingest time |
| `recto_documents_by_status` | gauge | `status` | Backlog by stage |
| `recto_documents_stale_processing` | gauge | — | Stranded ingest runs (see §4) |
| `recto_storage_gc_pending` | gauge | — | Pending object deletions |
| `recto_ingest_queue_depth` | gauge | — | arq queue length |
| `recto_worker_heartbeat{state}` / `recto_worker_heartbeat_age_seconds` | gauge | `state` | Worker liveness |
| `recto_guests_purged_total` | counter | — | Guest cleanup |
| `recto_metrics_collection_errors_total` | counter | — | DB unavailable during scrape |

Labels are bounded: route **templates**, never raw paths, user ids, document ids or emails. Scraping is per process — with multiple replicas, scrape each.

Suggested alerts:

- `recto_http_requests_total{status="5xx"}` rate > 1% for 5 min.
- `recto_documents_stale_processing > 0` for 15 min.
- `recto_ingest_queue_depth` growing monotonically for 10 min.
- `recto_worker_heartbeat{state="ok"} == 0` for 2 min.
- `recto_storage_gc_pending` > 1000 for 1 h (drainer stuck or storage rejecting deletes).
- p95 `recto_http_request_duration_seconds` for `/api/v1/chat` above the agreed SLO.

## 4. Stranded ingestion

A run holds a lease in `documents` (`processing_token`, `processing_started_at`). If the worker dies, the lease stays until it goes stale (`DOCUMENT_PROCESSING_STALE_SECONDS`, default 900).

```bash
make recover-stale                 # dry run: lists stranded documents
make recover-stale APPLY=1         # clears stale leases and re-enqueues
make recover-stale STALE_SECONDS=300   # narrower window
```

The dry run prints JSON with `lease_held`, `lease_age_seconds` and `idle_seconds` per document and never writes. `--apply` clears the lease, resets the status to `uploaded`, and enqueues `process_document`; the guarded `UPDATE` skips rows another operator already recovered.

Do **not** run `--apply` against documents whose stored object is missing — they will fail again. Check the storage key first, or run `make storage-reconcile` (dry run) to see missing objects.

## 5. Deploy and rollback

Deploy (Compose):

1. `make backup` (or verify the nightly backup ran).
2. `docker compose build api worker web`
3. `docker compose up -d` — Postgres/Redis health-gated; the API runs `alembic upgrade head`, then the worker starts only after the API is healthy.
4. Watch `docker compose ps` for the worker health check and `GET /readyz` for `worker: ok`.
5. Smoke test: sign in, upload one document, wait for `ready`, ask one question, confirm a citation resolves.

Rollback:

- **Code:** `docker compose up -d` with the previous image tags. Migrations `0011` are additive (three columns + an index); the previous code ignores them, so an image rollback does not require a schema rollback.
- **Schema:** `alembic downgrade -1` only if the previous image cannot tolerate the columns. It drops the lease columns; any in-flight ingest loses its lease and will be recovered as a stale job.
- **Data:** restore the last verified backup per `docs/m8-backup-restore.md`. Never restore over the live database from the same host without stopping the API and worker.

Graceful shutdown: the worker has `stop_grace_period: 330s` (longer than `job_timeout=300`); the API has 30 s. On `SIGTERM` the worker writes no heartbeat, so readiness reports `stale` within `WORKER_HEARTBEAT_TTL_SECONDS`.

## 6. Logs

- Every response carries `X-Request-ID`; inbound ids are reused, and a 500 returns `error.request_id`.
- Unhandled errors log request id, method, path and exception **type** only.
- Worker failures log `doc=<uuid>` and the exception type; the same message is stored on `documents.error` (owner-visible).
- Progress-publish failures log at debug with the exception type.
- Never logged: document text, prompts, tokens, API keys, cookies.

## 7. Configuration added in M8

| Variable | Default | Meaning |
|---|---|---|
| `TRUSTED_PROXY_CIDRS` | `127.0.0.1/32,::1/128` | Peers whose `X-Forwarded-For` is believed |
| `METRICS_ENABLED` | `true` | Disable `/metrics` with `false` |
| `METRICS_TOKEN` | unset | Require `X-Metrics-Token` / `Authorization: Bearer` |
| `DOCUMENT_PROCESSING_STALE_SECONDS` | `900` | Lease takeover threshold |
| `WORKER_HEARTBEAT_TTL_SECONDS` | `120` | Freshness window for worker readiness |

Production boot now rejects `DEBUG=true`, `COOKIE_SECURE=false`, an empty `CORS_ORIGINS` and a wildcard origin.

## 8. Verified vs blocked

- **Verified locally:** readiness semantics (ready/degraded/503), worker heartbeat, `/metrics` output and token gate, proxy-aware client identity, stale-job detection (8 stranded rows found), recovery apply (test), backup and restore drill.
- **Blocked (no Docker on this host):** `docker compose config`/`up`, container health checks, migration ordering inside containers, nginx TLS, volume permissions, resource-limit enforcement, `stop_grace_period` behaviour. The Compose file parses as YAML and was reviewed, but it has not been executed.
- **Not implemented:** hosted error tracking, circuit breaker, scheduled backups, log shipping.
