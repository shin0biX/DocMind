# Recto — Production Readiness

Status after M8. `done` = verified by running; `partial` = implemented and exercised locally but not on the target infrastructure; `missing` = not implemented; `blocked` = needs an environment this machine does not have.

Full detail: [M8 production audit](m8-production-audit.md), [reliability report](m8-reliability-report.md), [security report](m8-security-report.md), [API-mode report](m8-api-e2e-report.md), [operations runbook](m8-operations-runbook.md), [backup/restore](m8-backup-restore.md), [provider resilience](m8-cost-and-provider-resilience.md).

## Deployment

| Item | Status | Notes |
|---|---|---|
| `docker compose up` (api, worker, web, postgres, redis, minio) | **blocked** | Docker is not installed on this machine; the stack runs as local Postgres + Redis + uvicorn + arq + Vite |
| Compose configuration reviewed | done | restart policies, `init`, `no-new-privileges`, mem/cpu limits, log rotation, `stop_grace_period`, worker health check, AOF Redis, trusted-proxy ranges |
| Container health checks | partial | defined (`/readyz` for api, heartbeat for worker); never executed in containers |
| Migration ordering on boot | partial | `alembic upgrade head` wired; single-replica invariant documented |
| TLS termination / reverse proxy | partial | nginx config with security headers and SSE-friendly proxying; never tested with certificates |
| Secrets management | partial | env-only, fail-fast validation; no vault integration |
| Graceful shutdown | partial | uvicorn handles signals; worker grace period 330 s; not exercised in containers |
| CORS / CSP / security headers | done | enforced in config and nginx template; file-serving CSP asserted by tests |
| Persistent volumes | partial | compose declares them; restore path tested locally, not in containers |

**Blocker statement:** production readiness cannot be claimed for the Compose path until it is executed on a Docker host with a TLS certificate and a restored backup.

## Backups and recovery

| Item | Status |
|---|---|
| Database + local storage backup (`make backup`) | done (manual) |
| Manifest with sizes and SHA-256 | done |
| Restore script with live-DB refusal | done |
| Restore drill into a scratch database | **done in M8** — row counts identical, vector query and authenticated API request succeeded (126 users / 70 documents / 222 chunks / 258 messages / 71 files) |
| Scheduled execution (cron/timer) | missing |
| Documented RPO / RTO | done — RPO 24 h, RTO 1 h (`docs/m8-backup-restore.md`) |
| S3/MinIO object backup | missing — operator responsibility, warned by the script |

## Monitoring and diagnostics

| Item | Status |
|---|---|
| Structured logs with request ids | done (`X-Request-ID`, structlog contextvars) |
| `/metrics` (Prometheus text) | **done in M8; hardened in M9** — constant-time token gate (≥16 chars, whitespace rejected at boot), cached/deadline-bounded collection, nginx `404` on the public web container, cardinality regression test |
| Worker liveness | **done in M8** — Redis heartbeat + `/readyz` worker state + Compose health check |
| Degraded vs failed readiness | **done in M8** — Redis/worker degrade, Postgres/storage fail |
| Queue depth / failed job counters | done (metrics) |
| Provider failure/retry counters | partial — job outcomes and request errors are counted; per-provider error counters are not separate series |
| Storage usage per tenant | missing |
| CSRF on cookie-authenticated refresh/logout | **done in M9** — double-submit token + Origin allow-list, rotated per issuance |
| API-key hygiene | **done in M9** — `rc_` prefix for new keys, legacy `dm_` accepted, per-account management throttle, hash-only storage |
| Provider/model configuration validation | **done in M9** — boot-time syntax, credential, URL, timeout and embedding-dimension checks; no startup network calls |
| Error tracking (Sentry or equivalent) | missing |
| Cost dashboards | partial (ledger + `/usage`; no dashboard) |
| Dashboards/alerts provisioned | missing — rules suggested in the runbook, not deployed |

## Reliability

| Item | Status |
|---|---|
| Provider timeouts | done (`LLM_TIMEOUT_SECONDS`, first-token, idle, verify, decompose) |
| Retries with backoff | done (stream retry, arq `max_tries=3`) |
| Provider fallback list | done (`LLM_FALLBACK_MODELS`, 429 only) |
| Circuit breaker | missing |
| DB pooling | done (async pool, `pool_pre_ping`) |
| Duplicate ingest delivery | **done in M8** — database processing lease; duplicate delivery is a no-op |
| Crash recovery for ingest | **done in M8** — stale-lease takeover + `make recover-stale` (dry run default) |
| Reprocess during ingest | **done in M8** — `409 document_processing` |
| Cancelled stream persistence | **done in M8** — no partial message; regression test |
| SSE disconnect → cancel generation | partial (verified at the generator level; not load-tested) |
| Idempotent ingest | done (lease + delete/rebuild in one transaction) |
| Poison-file handling | done (M3 parser timeout, permanent rejections) |
| Rate limiting behind a proxy | **done in M8** — trusted-proxy CIDRs; spoofing ignored |

## Data lifecycle

| Item | Status |
|---|---|
| DB cascade on delete (documents → pages/chunks/messages…) | done |
| Physical file delete on document delete | done (M4 intent queue + drainer) |
| Account deletion (rows then files, per-file tolerance) | done |
| Orphan detection/GC | done (`make storage-reconcile`) |
| Guest expiry purge | done; **guest access tokens now also reject expiry (M8)** |

## Launch checklist

1. Bring the Compose stack up on a Docker host; exercise health, migrations, TLS, worker restart and a full ingest → ask → export flow. *(blocked here)*
2. Install the nightly backup timer and run one drill on a fresh host. *(drill done locally; schedule missing)*
3. Configure a bucket snapshot policy if `STORAGE_BACKEND=s3`. *(missing)*
4. Wire error tracking and scrape `/metrics` with the suggested alert rules. *(missing)*
5. Set `METRICS_TOKEN`, `COOKIE_SECURE=true`, `TRUSTED_PROXY_CIDRS`, and confirm `/readyz` reports `worker: ok`. *(documented)*
6. Ship M9 configuration hardening (`R-09`, `R-13`, `R-14`, CSRF on refresh).
