# M10 — Operations runbook

Commands assume the compose files used in this environment:

```bash
COMPOSE="docker compose -f docker-compose.yml -f /tmp/recto-m8/compose.verify.yml"
```

In production drop the override and use the default published ports.

> **Every destructive command below is marked DESTRUCTIVE with a verification
> step.** None of them were needed for routine recovery during M10.

## 1. Startup

```bash
$COMPOSE up -d
$COMPOSE ps
curl -fsS http://127.0.0.1:58000/readyz
```

Ready means `{"status":"ready"}` with `postgres`, `redis`, `storage`, `worker`
all `ok`. Migrations run inside the API entrypoint (`alembic upgrade head`); the
worker waits for healthy Postgres and Redis.

## 2. Shutdown

```bash
$COMPOSE stop            # SIGTERM, respects the grace period
# or
$COMPOSE down            # keeps volumes and the database
```

Never `down -v` unless the environment is disposable — it deletes
`docmind_appdata`, `pgdata` and `redisdata`.

Verify afterwards: `docker volume ls | grep docmind`.

## 3. Upgrade

1. `git pull` and rebuild: `$COMPOSE build api worker web`.
2. `$COMPOSE up -d` — recreate is safe; nginx re-resolves the API (resolver
   added in M10), so no 502 window.
3. Watch `curl /readyz` until `ready`, then check `alembic_version`.
4. Check the worker: `docker logs --tail 50 docmind-worker-1 | grep -i error`.

Rollback: rebuild the previous commit's images and `up -d` again. Migrations are
forward-only; restoring the previous release requires restoring the matching
backup (section 7).

## 4. Migration

```bash
docker exec docmind-api-1 alembic current
docker exec docmind-api-1 alembic upgrade head
```

The API entrypoint already does this at start. Never edit an applied migration.
Take a backup before a migration that rewrites data.

## 5. Health diagnostics

| Symptom | First command | Likely cause |
| --- | --- | --- |
| `/readyz` 503, `postgres: error` | `docker logs docmind-postgres-1` | DB down, disk full, bad credentials |
| `/readyz` 200 `degraded`, `redis: error` | `docker logs docmind-redis-1` | Redis down; rate limiting fails open |
| `worker: unknown` | `docker logs docmind-worker-1` | worker dead or heartbeat missing |
| 502 from nginx | `docker logs docmind-web-1` | API container down/recreated; check `upstream` in the log |
| 500 on upload | API log + `df -h` | storage volume full or permissions |

`GET /metrics` on the API port (not through nginx, which returns 404):
`recto_jobs_total`, `recto_job_duration_seconds`, `recto_http_requests_total`,
queue/worker gauges. Protect it with `METRICS_TOKEN` if the port is reachable
from an untrusted network.

## 6. Worker recovery

Normal: `$COMPOSE restart worker`. The startup path re-registers the heartbeat
and runs the stale-ingest reaper immediately.

Stuck document (`status=parsing`, old `processing_started_at`):

1. Check the reaper ran:
   `docker logs docmind-worker-1 | grep stale_ingest`
2. Manual recovery:
   ```bash
   PYTHONPATH=backend uv run python scripts/recover_stale_jobs.py --dry-run
   PYTHONPATH=backend uv run python scripts/recover_stale_jobs.py
   ```
3. If the row has no lease but never processes, re-enqueue:
   `POST /api/v1/documents/{id}/reprocess` (409 if a live run holds the lease).

## 7. Backup and restore

```bash
BACKUP_DIR=/srv/recto/backups BACKUP_KEY_FILE=/etc/recto/backup.key \
BACKUP_REMOTE=s3:recto-backups BACKUP_REQUIRE_OFFSITE=1 \
  scripts/backup_deploy.sh
```

Check: `cat /srv/recto/backups/last-success.json` and `last-failure.json`.
Alert when `last-success.at` is older than 26 hours.

Restore (DESTRUCTIVE to the **target** database only):

```bash
scripts/restore_deploy.sh <backup-dir> recto_restore /srv/recto/restored-storage
```

The script refuses `recto`, `postgres`, `template0`, `template1`. To promote a
restored dataset: stop API and worker, rename/restore into the live database
**after taking a fresh backup**, then start. Verify with `/readyz`, a document
listing, a file download and one question.

## 8. Storage reconciliation

Deletes queue intents in `storage_gc`; the worker drains them every 15 s. If
objects remain:

```bash
docker exec docmind-postgres-1 psql -U recto -d recto \
  -c "SELECT count(*), min(created_at) FROM storage_gc;"
```

A growing backlog with `worker: ok` means the drainer is failing — check
`docker logs docmind-worker-1 | grep storage_gc_drain`. Orphan objects (file
present, no row) can be listed by comparing the volume against
`documents.storage_key`; delete only after confirming the row is gone.

## 9. Failed backup / failed off-host copy

* `last-failure.json` present or `last-success` stale → run the backup manually
  and read the log; the script names the failing step (`pg_dump`, volume tar,
  encryption, rclone).
* `BACKUP_REQUIRE_OFFSITE=1` and the copy failed → exit 3; the local backup
  remains valid, but RPO is degraded until a remote copy succeeds.
* Lock error (exit 2) → another run is active; inspect `backups/.backup.lock/pid`
  before removing the lock by hand.

## 10. Disk-space warning

```bash
docker system df
df -h
```

Postgres data, `docmind_appdata` and backups compete for the same disk. Set an
alert at 80 %. To reclaim image layers: `docker image prune` (safe);
`docker volume prune` is **DESTRUCTIVE** and must never run on a live host.

## 11. Secret rotation

1. `JWT_SECRET`: update the environment, `up -d api worker`. All sessions are
   invalidated (access and refresh tokens fail signature checks) — expected.
2. Provider keys: update env, `up -d api worker`.
3. Backup encryption key: keep the old key until every backup encrypted with it
   has expired (retention window), then retire it. Store keys outside the host
   (password manager/KMS) — without the key, encrypted backups are lost.
4. API keys (user-facing): create a new key, move the client, delete the old
   one; `last_used_at` helps confirm the old key is idle.

## 12. Incident response

1. Declare severity; note the time.
2. Capture state before changes: `$COMPOSE ps`, `docker logs --tail 200` for
   each service, `/readyz`, `/metrics` snapshot.
3. Stop the bleeding: scale down the worker (`$COMPOSE stop worker`) if jobs are
   producing bad data; keep the API serving reads if possible.
4. Never delete volumes or databases to “clean up” during an incident.
5. Restore into an isolated target first, verify, then promote.
6. Write the timeline into `docs/` and add a regression test for any code defect.
