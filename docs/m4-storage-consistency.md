# M4 — Storage consistency, cleanup and resource lifecycle

**Date:** 2026-12-06
**Findings addressed:** R-08 (upload/delete ordering), R-11 (unbounded preview locks), the M3 residuals (LibreOffice cancellation, guest-quota race test, archive-validation concurrency).
**Scope:** upload, delete, reprocess, account deletion, guest purge, preview conversion, reconciliation CLI.

## 1. Failure modes reproduced against the current code

All were reproduced before any change, by reading the code and by fault injection in `backend/tests/test_storage_consistency.py`.

| Failure | Reproduction | Consequence before M4 |
|---|---|---|
| Object written, row never committed | `claim_object`/commit raises after `storage.put` in `upload_documents` | File left in storage with no row. Nothing ever found it again. |
| Upload interrupted between PUT and INSERT | process dies after `storage.put`, before `db.commit` | Same permanent orphan. |
| Delete DB failure after object deletion | `await storage.delete()` precedes `await db.delete(doc)` | Document row (and its chunks) survive pointing at a deleted file: every read of the document 404s while the library still lists it. |
| Delete storage failure | object delete raises | Request fails, row stays, object stays; retry happens only if the user tries again. |
| Duplicate upload, concurrent | two requests with the same bytes both pass the dedupe `SELECT` | Two rows and two objects for the same file. |
| Guest quota race | two concurrent uploads from one guest | Both passed the cap check. (M3 added the lock, but no test and the object write released it — see §3.) |
| Preview lock registry | `_PREVIEW_LOCKS.setdefault(doc.id, …)` and only cleaned on delete | One lock per document for the process lifetime. |
| LibreOffice timeout | `asyncio.wait_for(to_thread(convert…))` | The request returns but the converter keeps running; `subprocess.run(timeout=)` kills only the launcher, and `soffice.bin` survives. |
| Archive validation concurrency | each upload runs a thread that expands the whole archive | N concurrent uploads expand N archives at once. |

## 2. Consistency model

Object storage cannot join a database transaction, so the model is **intent-before-effect, delete-row-last**:

```
uploads:   INSERT storage_gc(key, upload-pending, due=now+grace)  → COMMIT
           PUT object
           INSERT document + DELETE storage_gc(key)               → COMMIT   (atomic pair)
deletes:   INSERT storage_gc(key, document-delete) + DELETE document → COMMIT
           DELETE object (immediately, best effort)
           drainer removes the intent row only after the object is gone
```

* The pending intent is committed **before** the object exists, so a crash at any later point leaves a row that names the object. The drainer deletes the object and then the row; deleting an absent object is success.
* The document insert and the intent removal share one transaction: either the object is referenced or it is queued for deletion, never both and never neither.
* Delete writes the intent in the same transaction as the row removal. A failed commit therefore leaves both the row and the object (consistent), and a failed object delete leaves an intent the drainer retries.
* Why not an outbox with a worker-only consumer: uploads need cleanup before a worker may be running (the API can accept files while arq is down). A row that is both the intent and the retry record covers both, and the drainer is a plain function used by the API, the worker cron and the CLI.
* Why not "delete rows then files": that is exactly the R-08 broken-row case. The file is only unreachable *after* the row is gone, and the intent is what makes it recoverable.

Retention separates "unreferenced" from "abandoned":
`STORAGE_GC_UPLOAD_PENDING_SECONDS=3600` (an upload intent cannot be drained before this) and `STORAGE_GC_RETENTION_SECONDS=86400` (reconciliation ignores objects younger than this, so an upload in flight is never deleted even if its intent is lost).

A unique index on `(user_id, file_hash)` makes duplicate uploads impossible; the loser of a concurrent upload rolls back, deletes the object it wrote and returns the winner's row. The migration queues any pre-existing duplicate keys for deletion before adding the index.

## 3. Changes

**Database** (`0010_storage_gc.py`): `storage_gc` table (`storage_key` unique, `reason`, `not_before`, `attempts`, `last_error`, `created_at`, index on `not_before`), unique `(user_id, file_hash)` on documents with a pre-clean step that queues duplicate files for deletion.

**`services/storage_gc.py`**: `queue_delete` (upsert, earliest deadline wins), `claim_object`, `drain` (bounded, `FOR UPDATE SKIP LOCKED`, exponential backoff up to an hour), `drain_keys` (immediate best effort after a commit).

**Upload** (`routers/documents.py`): pending intent committed before `PUT`; object and row claimed in one commit; any failure rolls back, drains the key immediately and returns `upload_failed` with no object and no row. Duplicate commit conflicts return the existing document. The guest cap is re-checked under the advisory lock inside the insert transaction (the earlier lock was released by the intent commit, which is why the race test initially failed).

**Delete**: `SELECT … FOR UPDATE` serialises concurrent deletes and reprocess; intents and row deletion commit together; the response succeeds once the row is gone, and a storage failure only delays the file deletion. Idempotent: the second delete is a 404 with no residue.

**Account deletion and guest purge**: both queue intents in the transaction that deletes the rows and drain afterwards.

**Worker**: `drain_storage_gc` runs every minute (`cron(second=15)`) in bounded batches; archive validation is semaphore-bounded (`ARCHIVE_VALIDATION_CONCURRENCY=2`); presentation previews use the cancellable converter.

**LibreOffice** (`services/parsers.py`, `services/slides.py`): conversion starts in its own session, and termination signals every member of that process group by pid (BSD/macOS refuses `killpg` across sessions), SIGTERM then SIGKILL, then reaps. The async converter awaits the process itself, so a timeout or a cancelled request kills the real process group instead of leaving a thread running.

**Preview locks (R-11)**: the per-document lock is popped on delete and is only held for the duration of a conversion; the registry is still a dict, but entries now live only as long as a document is previewed in that process. See residuals for the remaining long-lived case.

**Reconciliation** (`scripts/storage_reconcile.py`, `make storage-reconcile`): dry-run by default; drains due intents, deletes unreferenced objects older than the retention window, queues stale previews of failed documents, and marks documents whose file is missing as `failed` with a `storage_missing` error (never deletes the row). Bounded by `--limit`, emits one JSON log line per action and a summary; a second run is a no-op. It never treats a key with a GC intent as an orphan and never touches a referenced key.

## 4. Failure-injection and concurrency results

`backend/tests/test_storage_consistency.py` (14 tests, all passing):

- upload failure after the `PUT` → HTTP 500, zero rows, zero objects;
- delete commit failure → 500, row and object both intact;
- delete storage failure → 200, row gone, intent retained with `attempts ≥ 1`, drained later, object gone;
- two concurrent deletes → `{200, 404}`, object gone, no intents left;
- two concurrent guest uploads at cap 1 → `{200, 429}`, exactly one row;
- two concurrent identical uploads → same id twice, one row, one object;
- abandoned upload intent → not drained before its deadline, drained after, second drain is a no-op;
- worker parse failure → document `failed`, file still present for reprocess;
- archive validation with a semaphore of 1 and two parallel uploads → observed peak concurrency 1;
- reconcile dry-run → counts only, object still present; apply → orphan deleted, referenced and recent objects kept; re-run → zero deletions;
- missing-file reconciliation → row marked failed with `storage_missing`, row not deleted;
- a key with a pending intent is never treated as an orphan;
- LibreOffice sync and async timeouts with a fake converter that spawns a child: both the launcher and the child are gone after the timeout.

Full suite: **177 passed, 1 skipped** (live verifier gate), `ruff` clean.

## 5. Live check

On the running stack: upload `m4-check.txt` → object present; delete → row and object gone, `storage_gc` row 0. Dry run against the local database: `objects_scanned 55, orphan_objects 11, missing_objects 16, skipped_recent 7, stale_previews 1, gc_due 1` — all reported, nothing deleted. The missing files belong to documents seeded on another machine; applying would mark those documents failed, which is why the local run stayed in dry-run mode.

## 6. Operational instructions

```bash
# Report only (safe; default)
make storage-reconcile

# Drain the queue and delete old orphans, 200 actions max
make storage-reconcile APPLY=1 LIMIT=200

# Direct
PYTHONPATH=backend uv run python scripts/storage_reconcile.py --apply --limit 500 --retention-seconds 86400
```

`--apply` is required for any deletion; without it the script only reports. The worker cron drains the queue automatically; a healthy system should normally report `gc_due 0`. Missing-file reports mean the object was lost (volume, bucket) — re-upload the document or restore from `make restore`.

## 7. Remaining risks

- Reconciliation lists every key and every document: fine at current scale, but a bucket with millions of keys should move to a keyset/paginated scan. `--limit` bounds actions, not the scan.
- The preview lock registry still grows with the number of documents previewed in one process for the process lifetime; converting it to a `WeakValueDictionary` is the remaining part of R-11 and is not needed for correctness.
- A crash between `PUT` and the intent commit would orphan an object; the intent is committed before the PUT precisely to make that window empty, but a storage client that retries a `PUT` internally could still write after a crash. Reconciliation catches that after the retention window.
- The missing-file path marks documents failed rather than recreating them; recovery is re-upload or restore.
- LibreOffice process-group scanning uses `ps`; on a system without `ps` it falls back to `killpg`, which may be refused across sessions (macOS). The tests cover the `ps` path.
