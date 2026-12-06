# Recto — M8 Backup and Restore

**Claim under test:** a backup can be restored into a clean database and the application still serves the restored tenant data, with vectors and files intact.

**Result:** the drill succeeded on this machine. This is a local drill against a scratch database, not a fresh-host disaster recovery test.

---

## 1. What the backup covers

`scripts/backup.sh` writes one timestamped directory:

| Artifact | Contents |
|---|---|
| `recto.dump` | `pg_dump --format=custom --exclude-extension=vector` — schema, rows, sequences, indexes (HNSW/GIN are rebuilt by the dump) |
| `storage.tar.gz` | The local storage tree (`STORAGE_LOCAL_PATH`), byte-identical archive |
| `manifest.txt` | Stamp, UTC creation time, storage backend, file count, dump bytes, archive bytes, archive SHA-256 |

**Not covered:**

- **S3/MinIO objects** when `STORAGE_BACKEND=s3`. The script prints a warning and dumps only the database; the bucket must be snapshotted with the provider's tooling. This is the single biggest recovery gap for an S3 deployment and is why the launch checklist requires a bucket-level snapshot policy before go-live.
- **Redis.** The queue is transient; with AOF enabled (now set in Compose) queued jobs survive a Redis restart, but Redis is not part of the backup. A lost queue is recovered by `scripts/recover_stale_jobs.py` re-enqueuing documents left in a processing state.
- **Secrets and configuration.** `JWT_SECRET`, provider keys and `DATABASE_URL` live in the environment; they must be stored in the operator's secret manager. Without the original `JWT_SECRET`, restored sessions are invalid (acceptable: users sign in again) and `user_model_settings` encrypted with the old key cannot be decrypted.

## 2. Drill performed (2026-12-07)

```
BACKUP_DIR=/tmp/recto-m8/backups ./scripts/backup.sh
  database -> recto.dump (pg_dump 18.7, 378,105 bytes)
  storage  -> storage.tar.gz (71 files, 7,770,439 bytes)
  storage_sha256=11296a2a87189b64b30883b53b3cef5b7e36dccfc1bfa198ae17a961e0d00e1f

createdb recto_m8_restore
STORAGE_LOCAL_PATH=/tmp/recto-m8/restored-storage \
  ./scripts/restore.sh /tmp/recto-m8/backups/<stamp> \
  --target postgresql://<user>@127.0.0.1:5432/recto_m8_restore --yes --with-storage
  users 126 · documents 70 · chunks 222 · messages 258
```

### Consistency checks

| Check | Source | Restored | Result |
|---|---|---|---|
| users | 126 | 126 | match |
| documents | 70 | 70 | match |
| doc_pages | 164 | 164 | match |
| chunks | 222 | 222 | match |
| conversations | 128 | 128 | match |
| messages | 258 | 258 | match |
| `storage_gc` intents | 0 | 0 | match |
| chunks with NULL embedding | 0 | 0 | match |
| orphan chunks / pages | 0 / 0 | 0 / 0 | match |
| restored storage files | — | 71 | archive extracted |

### Functional checks against the restored database

- **Vector index works:** a `embedding <=> :vec ORDER BY distance LIMIT 1` query returned a row with a distance — the HNSW index and `vector` type survived.
- **Authentication works:** a token minted for a restored user was accepted by the real app with `get_db` pointed at the restored database; `GET /api/v1/documents` returned `200` with that user's documents and `GET /api/v1/usage` returned `200` with the account email.
- **Row ↔ object consistency:** 20 of the 38 documents joined to a user had no stored object. Every one of those rows belongs to a test account (`m8-…@example.com`, `storage-…@example.com`) created by integration tests that wrote to a pytest temp directory, or to earlier M4 fault-injection rows. This is pre-existing local test residue, **not** a backup defect: the backup faithfully captured the storage directory it was given, and the affected rows were already inconsistent before the backup. It is the exact condition `make storage-reconcile` exists to report.

## 3. Targets

| Property | Target | Basis |
|---|---|---|
| RPO | 24 h (nightly) | Backup is a full dump + storage archive; a nightly timer is sufficient for a document workbench. For tighter RPO, run `pg_dump` every 6 h and snapshot storage incrementally. |
| RTO | 1 h | Measured locally: backup 8 s, restore 4 s, checks 5 s. The hour covers provisioning, extension check, restore, migration verification and a smoke test. |
| Retention | 7 daily by default (`BACKUP_KEEP`) | Increase for compliance; the script prunes oldest-first by name. |
| Encryption | Required at rest | The archive contains document bytes and password hashes. Encrypt the backup volume or wrap with `age`/`gpg`; do not store backups in the app's own storage bucket. |
| Verification | Monthly drill | Restore into a scratch database, compare counts, run one authenticated retrieval against restored data. |

## 4. Restore procedure (production)

1. Stop the API and worker (or put them behind maintenance) so no new writes occur.
2. Provision an empty database and run `CREATE EXTENSION IF NOT EXISTS vector;` as a superuser.
3. Set `STORAGE_LOCAL_PATH` to the target storage root (or restore the bucket snapshot for S3).
4. Run `scripts/restore.sh <dir> --target <dsn> --yes --with-storage`.
5. Confirm the printed row counts against the manifest/source.
6. Start the API (runs `alembic upgrade head`) and the worker.
7. Smoke test: `/readyz` (expect `worker: ok` after the heartbeat), sign in, open one document, ask one question, confirm a citation resolves.
8. Run `make storage-reconcile` (dry run) and compare reported missing/orphan objects before deleting anything.

## 5. Known limitations

- No automated schedule is installed (M8 adds no cron/systemd unit); the operator must schedule `scripts/backup.sh`.
- No off-host copy: a backup on the same disk as the database is not disaster recovery.
- The drill ran on the same host and PostgreSQL version as the source. A cross-version restore (e.g. PG 16 → 18) is not verified.
- S3 object backup remains the operator's responsibility and is untested here.
