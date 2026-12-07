# M10 — Restore drill

A backup is only a hypothesis until it has been restored. This drill restored
the scheduled backup into an **isolated** database and object directory, then
ran an isolated API against them.

## 1. Procedure

```bash
BACKUP_KEY_FILE="$HOME/.recto-backup.key" \
  scripts/restore_deploy.sh \
    "$HOME/.recto-m10-backups/recto-<stamp>" \
    recto_m10_restore \
    "$HOME/.recto-m10-restore/storage"
```

`restore_deploy.sh` verifies every `sha256` from `manifest.json`, decrypts into
a temporary directory, refuses targets named `recto`, `postgres`, `template0`
or `template1`, terminates lingering sessions **of the isolated target only**,
drops/creates that database, restores the dump, extracts the object archive and
prints row counts. It never touches the live database or the live volume.

Then an isolated API container was started against the restored resources:

```bash
docker run -d --name m10-restore-api --network docmind_default --env-file .env \
  -e DATABASE_URL=postgresql+asyncpg://recto:recto@postgres:5432/recto_m10_restore \
  -e STORAGE_BACKEND=local -e STORAGE_LOCAL_PATH=/restored/storage \
  -e ENVIRONMENT=development -e COOKIE_SECURE=false \
  -p 127.0.0.1:58001:8000 \
  -v "$HOME/.recto-m10-restore/storage":/restored/storage \
  docmind-api
```

`alembic upgrade head` ran on the restored database and was a no-op (already at
`0011`), which is the expected path for restoring into the same release.

## 2. Restoration results

```
counts in restored database:
{"users":1,"documents":3,"pages":12,"chunks":10,...}
objects restored: 3 file(s)
```

| Check | Result |
| --- | --- |
| Checksum verification | passed for both artefacts |
| Decryption with key file | passed |
| `/readyz` on the isolated instance | `ready` (postgres, redis, storage, worker, providers) |
| Document listing | 3 documents, all `ready`, page/chunk counts match the backup manifest |
| Original file download | `200`, **sha256 identical to `evals/corpus/enterprise_ops_manual.pdf`** |
| Page text | 10 pages, 8885 characters |
| Question over restored data | streamed answer with 3 citations |
| Citation integrity | all 3 `chunk_id`s exist in the restored `chunks` table, page ranges and bboxes present |
| Conversation reload | 2 messages, `grounding.fully_grounded = true`, 1 citation, per-claim verifier reason preserved |
| Export | Markdown export `200`, 297 characters |
| Deletion after restore | `200`, then `404`; `chunks` and `doc_pages` rows for that document = 0 |
| Storage GC | delete queued a `storage_gc` row (drainer runs in the live worker, not in the isolated instance) |

Two defects were found by this drill and fixed:

1. **Objects restored one level too deep.** The archive captured `/data`
   (whose child is `storage/`), so files landed under
   `storage/storage/<user>/...` and `/documents/{id}/file` returned 404 while
   metadata still served. Fixed by archiving `-C /data/storage .`. Re-verified:
   byte-identical download.
2. **Restore refused while the previous drill container held a connection**
   (`database is being accessed by other users`). Fixed by terminating sessions
   of the isolated target only, before `DROP DATABASE`.

## 3. Recovery objectives

| Objective | M8 target | Evidence from this drill |
| --- | --- | --- |
| RPO | 24 h | Only met if the nightly job runs and the copy is off-host. **Off-host copy is not installed**, so the current RPO is “whatever survives host loss”, i.e. unmet. |
| RTO | 1 h | Measured restore: checksum + decrypt + dump restore + extract ≈ 2 s for a 100 KB dataset, plus ~20 s container start and readiness. On this dataset RTO is minutes, but the measurement is small-data; no evidence for a large dataset. |

The RTO figure is a measurement, not a capacity claim: a production-sized
database (GBs) has not been restored, and the drill ran on the same host (no
cross-host network time, no remote artefact download).

## 4. What the drill does not cover

* Restoring from an off-host copy (none exists).
* Restoring into a different PostgreSQL major version.
* Key rotation / restore with a previous encryption key.
* Disk-full or corrupted-backup scenarios (checksum failure path is implemented
  and refuses the restore, but was not exercised).
* Rebuilding derived indexes from scratch — pages, chunks and embeddings are
  restored as data, which is the supported recovery path.

## 5. Cleanup

The isolated API container was removed and `recto_m10_restore` dropped with
`DROP DATABASE IF EXISTS`, scoped to the drill database. The live database,
the live volume and the backup folder were left untouched.
