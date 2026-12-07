# M10 — Deployment preflight

Environment audit performed before the stack was started. Everything here is
reproducible with the commands shown.

## 1. Host and toolchain

| Item | Value |
| --- | --- |
| OS | macOS (darwin), Colima VM running Ubuntu 24.04.4 LTS |
| Docker daemon | 29.5.2 (Docker Desktop daemon replaced by Colima) |
| Docker Compose | v5.8.1 (Compose plugin, `docker compose`) |
| Project dir | `/Users/shin0bix/Documents/faltu/DocMind` |
| Branch / HEAD | `main` @ `2a620e3` (M9 documentation commit) |
| Local Postgres / Redis | already listening on 5432 / 6379 (host services, untouched) |

```bash
docker version --format '{{.Server.Version}}'
docker compose version
git rev-parse --short HEAD
```

Local Postgres/Redis occupancy is why the verification stack runs with a
host-port override (`/tmp/recto-m8/compose.verify.yml`: postgres 55432,
redis 56379, api 58000, web 58080). Container-internal ports are unchanged, so
the deployed topology is the real one.

## 2. Images

| Image | Size | Notes |
| --- | --- | --- |
| `docmind-api` | 1.53 GB | Python 3.12-slim, uv sync from committed lockfile |
| `docmind-worker` | 1.53 GB (same base) | arq worker, same image, different command |
| `docmind-web` | 105 MB | nginx alpine + Vite build output |

All three build from the repository lockfiles (`uv.lock`, `package-lock.json`);
no dev-only paths are copied in. `api`/`worker` run as a non-root user, `web`
runs nginx as PID 1 with its own config.

```bash
docker compose -f docker-compose.yml -f /tmp/recto-m8/compose.verify.yml build
docker images --format '{{.Repository}} {{.Size}}' | grep docmind
```

## 3. Compose configuration findings

* `docker compose config` exits 0 with the override files applied.
* Services: `postgres`, `redis`, `api`, `worker`, `web` (+ optional `minio`).
* Every service has a healthcheck; `api` and `worker` depend on
  `postgres: service_healthy` and `redis: service_healthy`.
* Restart policy `unless-stopped` on application services.
* Worker memory limit 3 GB (`3221225472` bytes), API/web limits set in compose.
* Volumes: `docmind_appdata` mounted at `/app/data` (documents under
  `/app/data/storage`); postgres/redis have their own named volumes.
* Logging: json-file with rotation (`max-size`, `max-file`).
* Health endpoints: `/healthz` (liveness), `/readyz` (postgres, redis, storage,
  worker heartbeat, provider names).
* Metrics: `/metrics` served by the API process only; nginx returns 404 for the
  public `/metrics` path.
* `minio` is behind `profiles: ["s3"]` and `image: ${MINIO_IMAGE:-minio/minio:latest}`.
  Docker Hub no longer serves `minio/minio` anonymously and Quay returned 401
  from this host, so the S3 profile is opt-in and `STORAGE_BACKEND=local` is the
  verified path. This is recorded in `DECISIONS.md`.

## 4. Secrets and configuration hygiene

* No `.env` is tracked; `.env.example` contains placeholders only.
* `git ls-files | grep -i '\.env\|key\|pem'` returns only `.env.example`.
* `JWT_SECRET`, provider keys and `COOKIE_SECURE` are supplied at run time.
* Production mode refuses a default `JWT_SECRET`, wildcard CORS or empty
  `CORS_ORIGINS` (`app/config.py::_check_production_safety`).

## 5. Baseline test run before changes

```
354 passed, 1 skipped          # M9 baseline, PYTHONPATH=backend uv run pytest -q
ruff: All checks passed
tsc --noEmit: clean
vitest: 17 passed
vite build: ok
```

## 6. Missing credentials / blocked infrastructure

| Item | Status |
| --- | --- |
| Off-host backup destination (rclone remote / S3 bucket + credentials) | **Not provided** — backup script supports `BACKUP_REMOTE` + `BACKUP_REQUIRE_OFFSITE`, but no destination could be installed. Documented as blocked in `m10-backup-automation.md`. |
| MinIO / S3 object path | Not exercised: image unavailable from this host and no S3 endpoint provided. Local volume path verified instead. |
| Tesseract / OCR | Not installed in the image; `OCR_ENABLED=false`. Scanned-PDF OCR remains untested (unchanged from M8). |
| Public CA certificate | Local self-signed CA only; public certificate validation not performed. |

## 7. Deployment risks identified in preflight

1. nginx resolved `api` once at start (no `resolver`), so recreating the API
   container produced 502s until a reload. **Fixed** in `frontend/nginx.conf`
   and verified in `m10-tls-proxy-verification.md`.
2. A SIGKILLed worker left documents in `parsing` forever; arq never retries an
   orphaned job. **Fixed** with a stale-ingest reaper (`reap_stale_ingests`),
   tested and verified live.
3. Host Postgres/Redis collision forces port remapping; production hosts must
   keep 5432/6379 free or use the same override pattern.
4. Local storage means backups must copy the Docker volume, not just `pg_dump`.
   The backup script does both.
