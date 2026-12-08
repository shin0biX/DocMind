# Recto — Production Readiness

Status after **M11** (2026-12-08). `done` = verified by running; `partial` = implemented and exercised locally but not on the target infrastructure; `missing` = not implemented; `blocked` = needs an environment this machine does not have.

M11 detail: [off-host backup and restore verification](m11-backup-offsite.md), [alerting](m11-alerting.md). M10 detail: [preflight](m10-deployment-preflight.md), [Compose verification](m10-compose-verification.md), [TLS/proxy](m10-tls-proxy-verification.md), [production workflow](m10-production-workflow.md), [browser](m10-browser-verification.md), [backup automation](m10-backup-automation.md), [restore drill](m10-restore-drill.md), [API-key activity](m10-api-key-activity.md), [operations runbook](m10-operations-runbook.md). Earlier: [M8 production audit](m8-production-audit.md), [reliability report](m8-reliability-report.md), [security report](m8-security-report.md), [API-mode report](m8-api-e2e-report.md), [backup/restore](m8-backup-restore.md), [provider resilience](m8-cost-and-provider-resilience.md).

**Verdict: Conditionally Ready.** Deployment, TLS, the full workflow and a verified restore are demonstrated on a real Compose stack. M11 added S3-compatible off-host transport with read-back verification, per-object integrity records, a restore that is verified from the remote copy (download → isolated restore → API download → citation check → ingest), alerting for backup/restore/runtime failures, and measured recovery times. What is still missing is the destination itself: the S3-compatible endpoint used for every check runs on this host, so **survival of host loss has not been demonstrated** and the 24 h RPO is only met once `BACKUP_S3_URI`/credentials point at a genuinely remote bucket. OCR and the browser file picker also remain untested.

## Deployment

| Item | Status | Notes |
|---|---|---|
| `docker compose up` (api, worker, web, postgres, redis, minio) | **done** (minio behind the `s3` profile) | Colima Docker 29.5.2 + Compose 5.8.1; 5 services all healthy, `alembic_version=0011` (`docs/m10-compose-verification.md`) |
| Compose configuration reviewed | done | restart policies, `init`, `no-new-privileges`, mem/cpu limits, log rotation, `stop_grace_period`, worker health check, AOF Redis, trusted-proxy ranges |
| Container health checks | done | `/healthz`, `/readyz` (postgres/redis/storage/worker) observed healthy, `degraded` with Redis down, 503 with Postgres down |
| Migration ordering on boot | done | `alembic upgrade head` ran in-container; `0011` current; no-op on a restored same-version database |
| TLS termination / reverse proxy | done (local CA) | HTTPS 200 with CA verification, HTTP→HTTPS 301, cookies `Secure`/`HttpOnly`, CSRF rotation and origin rejection verified through nginx (`docs/m10-tls-proxy-verification.md`); public CA chain untested |
| Secrets management | partial | env-only, fail-fast validation; no vault integration |
| Graceful shutdown | done | Compose SIGTERM handled; worker restart/crash recovery observed, stale ingests reaped |
| CORS / CSP / security headers | done | enforced in config and nginx; `/metrics` 404 on the public proxy; self-signed cert `Strict-Transport-Security` present |
| Persistent volumes | done | uploads survive restarts; backup archive + isolated restore reproduced byte-identical files |

**Blocker statement (remaining):** production readiness still needs a genuinely off-host backup destination (bucket + credentials, ideally with object lock); everything else in the Compose path has been executed.

## Backups and recovery

| Item | Status |
|---|---|
| Database + local storage backup (`make backup`) | done (manual) |
| Manifest with sizes and SHA-256 | done |
| Restore script with live-DB refusal | done |
| Restore drill into a scratch database | **done in M8** — row counts identical, vector query and authenticated API request succeeded (126 users / 70 documents / 222 chunks / 258 messages / 71 files) |
| Scheduled execution (cron/timer) | **done in M10** — daily 03:00 `launchd` agent + `systemd` units in `deploy/backup/`; scheduled run evidenced (`docs/m10-backup-automation.md`) |
| Documented RPO / RTO | **measured in M11** — RPO 24 h (daily schedule), RTO 23 s to service-ready and 44 s to back up 1.2 GiB / 309 objects on this host (`docs/m11-backup-offsite.md`) |
| Off-host copy over S3 API (`boto3`) | **done against a local S3-compatible endpoint** — upload, size re-read, download and SHA-256 read-back on every run; `BACKUP_REQUIRE_OFFSITE=1` makes a missing copy exit 3 |
| Genuine remote bucket | **blocked** — no destination or credentials were available; every check used an endpoint on this host |
| Bucket versioning / object lock | partial — versioning requested and reported; object lock unsupported by the endpoint, so `BACKUP_S3_OBJECT_LOCK=1` fails rather than pretending immutability |
| Per-object integrity (`manifest.objects`) | done — SHA-256 for every stored file, compared on restore |
| Restore verified from the remote copy | **done** — remote download, checksums, isolated Postgres/Redis/API/worker, API file download hash match, grounded answer with resolved citations, post-restore ingest |
| Failure modes (missing credentials, unreachable endpoint, corrupted artefact, interrupted upload, offsite required but unset) | **done** — each returns a non-zero exit and refuses to claim success |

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
| Dashboards/alerts provisioned | **done in M11** — `scripts/monitor_alerts.py` scheduled every 15 min (launchd/systemd), `alerts.json` + exit code + optional webhook/textfile, Prometheus rules in `deploy/monitoring/`; induced failures verified (`docs/m11-alerting.md`). No dashboard. |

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

1. ~~Bring the Compose stack up on a Docker host; exercise health, migrations, TLS, worker restart and a full ingest → ask → export flow.~~ **done in M10.**
2. ~~Install the nightly backup timer, S3 off-host transport (`scripts/backup_s3.py`) and remote restore verification (`scripts/restore_verify.sh`).~~ All verified against a local S3-compatible endpoint (`docs/m11-backup-offsite.md`); **genuine remote destination still missing** — configure `BACKUP_S3_URI` + credentials on separate hardware (`BACKUP_S3_OBJECT_LOCK=1` recommended) and observe one scheduled off-host run.
3. Configure a bucket snapshot policy if `STORAGE_BACKEND=s3`. *(missing; MinIO image unavailable from this host)*
4. ~~Add automated backup-age, restore-verify, readiness, worker and disk alerts (`scripts/monitor_alerts.py`).~~ **done in M11 (`docs/m11-alerting.md`)**; hosted error tracking (Sentry-equivalent) and live Prometheus scraping (`deploy/monitoring/recto.rules.yml`) remain optional operator wiring.
5. Set `METRICS_TOKEN`, `COOKIE_SECURE=true`, `TRUSTED_PROXY_CIDRS` in production, and confirm `/readyz` reports `worker: ok`. *(documented and exercised)*
6. ~~Ship M9 configuration hardening (`R-09`, `R-13`, `R-14`, CSRF on refresh).~~ **done (`R-09` closed in M10).**
