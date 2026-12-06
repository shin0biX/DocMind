# Recto — Production Readiness

Status as of the audit. `done` = verified by running, `partial` = implemented but not exercised end to end, `missing` = not implemented, `blocked` = needs an environment this machine does not have.

## Deployment

| Item | Status | Notes |
|---|---|---|
| `docker compose up` (api, worker, web, postgres, redis, minio) | **blocked** | Docker is not installed on the review machine; the stack has been run as local Postgres + Redis + uvicorn + Vite only |
| Container health checks | partial | defined in compose, never exercised |
| Migration ordering on boot | partial | Alembic `upgrade head` wired, not validated in a container |
| TLS termination / reverse proxy | missing | Nginx config exists in the web image, never tested with certificates |
| Secrets management | partial | env-only, fail-fast validation for `JWT_SECRET`/CORS; no vault integration |
| Graceful shutdown | partial | uvicorn handles signals; worker drain not tested |
| CORS / CSP / security headers | done | enforced in config and nginx template; CSP asserted by tests on file serving |
| Persistent volumes | partial | compose declares them; restore path untested |

**Blocker statement:** production readiness cannot be claimed until the compose path is executed on a Docker host with a real TLS certificate and a restored backup. This is recorded as R-18.

## Backups and recovery

| Item | Status |
|---|---|
| Database + storage backup script (`make backup`) | done (manual) |
| Manifest with sizes and sha256 | done |
| Scheduled execution (cron/timer) | missing |
| Restore script with live-DB refusal | done (manual, tested locally) |
| Restore drill on a fresh host | missing |
| Documented RPO / RTO | missing |

Proposed targets: RPO 24 h (nightly backup), RTO 1 h (restore + migrate + smoke test). Achievable with a nightly timer plus a monthly drill.

## Monitoring and alerting

| Item | Status |
|---|---|
| Structured JSON logs with request ids | partial (request-id tracing exists; JSON formatting not standardised) |
| Error tracking (Sentry or equivalent) | missing |
| Latency metrics per route | missing |
| Queue depth / failed job metrics | missing |
| Provider failure and retry metrics | missing |
| Storage usage per tenant | missing |
| Cost per feature (ledger exists, dashboards absent) | partial |
| `/metrics` endpoint | missing |

Minimum viable set before launch: request latency histogram, ingest job success/failure counter, provider error counter, queue depth gauge, `/healthz` + `/readyz` already present.

## Reliability

| Item | Status |
|---|---|
| Provider timeouts | done (`LLM_TIMEOUT_SECONDS`, first-token, idle) |
| Retries with backoff | done (stream retry, arq `max_tries=3`) |
| Provider fallback list | done (`LLM_FALLBACK_MODELS`) |
| Circuit breaker | missing |
| DB connection pooling | done (SQLAlchemy async pool) |
| Worker health check | missing |
| SSE disconnect → cancel generation | partial (heartbeats stop on disconnect; provider cancellation not load-tested) |
| Idempotent ingest | done (verified in worker tests) |
| Poison-file handling | done (`M3`: `parse_runner` child timeout + `DocumentRejected` non-retry, see `docs/m3-ingestion-security.md`) |

## Data lifecycle

| Item | Status |
|---|---|
| DB cascade on delete (documents → pages/chunks/messages…) | done |
| Physical file delete on document delete | done (`M4`: `storage_gc` intent queue + `arq` drainer, see `docs/m4-storage-consistency.md`) |
| Account deletion (rows then files, per-file tolerance) | done |
| Orphan detection/GC | done (`M4`: `scripts/storage_reconcile.py` dry-run/repair reconciler + `0010_storage_gc`) |
| Guest expiry purge | done (worker job) |

## Launch checklist

1. Bring the compose stack up on a Docker host; exercise health, migrations, TLS, and a full ingest → ask → export flow.
2. Restore the latest backup into a scratch database; diff row counts.
3. Install the nightly backup timer and run one drill.
4. Wire error tracking + the minimum metrics set.
5. ~~Ship M3 (resource bounds)~~ — **done** (`docs/m3-ingestion-security.md`).
6. ~~Re-run the expanded evaluation (M7)~~ — **done** (`docs/m7-evaluation-hardening.md`, 125-Q offline/CrossEncoder + 60-Q live `opencode-go`; paid `OPENAI_API_KEY`/`GEMINI_API_KEY` cloud embeddings still pending keys).
7. Ship M9 configuration hardening (`R-09`, `R-13`, `R-14`).
