# M10 — Compose deployment verification

Evidence from actually running the stack, not from building images.

## 1. Startup

```bash
docker compose -f docker-compose.yml -f /tmp/recto-m8/compose.verify.yml \
               -f /tmp/m10-tls.override.yml up -d
docker ps --format '{{.Names}}\t{{.Status}}'
```

Result (all healthy, minutes of uptime shown at the check):

```
docmind-api-1       Up (healthy)
docmind-worker-1    Up (healthy)
docmind-web-1       Up (healthy)
docmind-postgres-1  Up (healthy)
docmind-redis-1     Up (healthy)
```

* Migrations ran from the API entrypoint: `alembic_version = 0011`, 18 public
  tables present.
* Worker registered its heartbeat; `/readyz` returned
  `{"status":"ready","postgres":"ok","redis":"ok","storage":"ok","worker":"ok",
  "worker_heartbeat_age_seconds":1–8}`.
* Volume `docmind_appdata` is mounted at `/app/data`; uploads survive container
  restarts (verified by re-listing documents after restarts).
* Internal services are not published: only `web` (80/443) and the API port are
  bound to loopback in the verification override; postgres/redis are published
  only for the drill at `127.0.0.1` or container-network only in production.

## 2. Dependency outage behaviour

| Test | Observed |
| --- | --- |
| `docker stop postgres` | `/readyz` → **503** `{"status":"not_ready","postgres":"error",...}` — load balancer stops routing |
| `docker start postgres` | back to **200 ready** without restarting the API |
| `docker stop redis` | `/readyz` → **200 `degraded`** (`redis":"error","worker":"unknown"`); the API keeps serving |
| `docker start redis` | back to `ready`; heartbeat key restored from Redis AOF |
| `docker restart api` | `/healthz` 200 again after the container is healthy |
| `docker restart redis` (AOF on) | heartbeat survived; `/readyz` stayed `ready` |
| `docker restart postgres` | recovered to 200 within the poll window |

This matches the design: Postgres is a hard dependency (503), Redis is a
degradation (rate limiting fails open, progress stream unavailable).

## 3. Container restart / persistence

* Documents, pages and chunks remain after `docker compose restart` of api,
  worker and web (rows and files are in Postgres + the volume).
* Worker restart re-registers the heartbeat within one cron tick (30 s).
* Restart policy `unless-stopped` restarts a killed worker automatically; a
  restart count of 0 after a manual `docker kill` confirmed the policy fires
  through Compose, not a crash loop.

## 4. Crash during ingestion — defect found and fixed

**Test:** upload a 10-page PDF, `docker kill` the worker 1 s later, restart it,
poll the document.

**Before the fix:** the document stayed `parsing` with a live `processing_token`
for more than 120 s and never recovered. Root cause: a SIGKILLed worker never
raises, so arq's retry never fires; the DB lease stayed held and nothing
re-enqueued the job. The row was stranded until an operator ran
`scripts/recover_stale_jobs.py`.

**Fix:** `backend/app/worker.py` gained `find_stale_ingests()` and
`reap_stale_ingests()`, run from a cron (`second={5,35}`) and once on worker
startup. A document is re-enqueued when it holds a lease older than
`INGEST_REAPER_AFTER_SECONDS` (default 90), is in a processing status, and has
no run heartbeat in Redis. Re-enqueue is deduplicated per document per minute;
the existing lease rules make a duplicate delivery a no-op, so no double
chunking is possible.

**After the fix, live verification:**

| Check | Result |
| --- | --- |
| Pre-existing stuck document on worker start | recovered to `ready` on startup |
| Fresh kill-during-ingest | `ready` within 120 s, no operator action |
| `chunk_count` vs chunk rows vs distinct ordinals | `5 / 5 / 5` (no duplicates) |
| Lease cleared after recovery | yes (`processing_token IS NULL`) |
| Documents left in `parsing` | 0 |

Regression tests: `backend/tests/test_m10_stale_ingest_reaper.py` — 5 tests
(candidate selection, heartbeat skip, per-minute dedupe, disabled flag, startup
recovery). All pass.

## 5. nginx stale upstream — defect found and fixed

**Test:** `docker compose up -d api` after a rebuild (new container IP), then
request `/healthz` through the web container.

**Before the fix:** nginx kept proxying to the old container IP
(`connect() failed (111: Connection refused) ... upstream: http://172.18.0.4:8000`)
→ 502 until `nginx -s reload`. Every upgrade would produce a 502 window.

**Fix:** `frontend/nginx.conf` now declares Docker's resolver and proxies via a
variable so the name is re-resolved:

```nginx
resolver 127.0.0.11 valid=10s ipv6=off;
set $api_upstream http://api:8000;
proxy_pass $api_upstream$request_uri;
```

**After the fix:** rebuild + recreate of the API kept `/healthz` and `/api/...`
at 200 with no reload; the TLS server block was updated the same way.

## 6. Shutdown and grace period

* `docker compose stop` sends SIGTERM; uvicorn and arq exit within the compose
  `stop_grace_period`, no rows left in a processing state because the reaper
  recovers them if a job was mid-flight.
* `worker_shutdown` removes the heartbeat key, so readiness reports a dead
  worker immediately instead of waiting for TTL expiry.
* No `docker compose down -v` was run; volumes were never deleted.

## 7. Resource limits

`worker` is capped at 3 GB and stayed well below it during a 10-page ingest
(observed RSS in `docker stats` during the workflow run). Parsing runs in a
bounded subprocess with a deadline, so a pathological PDF cannot grow the
container without limit.
