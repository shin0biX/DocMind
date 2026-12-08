# M11 — Off-host backups, verification and measured recovery

Status: **implemented and exercised end-to-end against an S3-compatible endpoint
running on this host. A genuine off-host bucket has not been available, so the
off-host protection claim remains open.** Everything below states which half was
observed and which was not.

- [Alerting](m11-alerting.md)
- [Operations runbook](m10-operations-runbook.md)
- [M10 backup automation](m10-backup-automation.md) · [M10 restore drill](m10-restore-drill.md)

## Why this milestone exists

M10 produced an encrypted backup and restored it, but the copy lived on the same
disk as the database. A backup that shares a failure domain with the data is not
disaster recovery, and no amount of successful uploads proves the opposite. M11
therefore changes three things:

1. every backup can be copied to any S3-compatible endpoint, and the run fails
   when the copy or its read-back fails;
2. every backup records a SHA-256 for **each stored object**, so a restore can
   prove byte-identical documents rather than matching row counts;
3. a restore is verified behaviourally — download from the copy, restore into an
   isolated stack, fetch a document through the API and compare its hash, ask a
   question and resolve its citations, then ingest a new file.

## Architecture

```
pg_dump ─┐
         ├─ tar /data/storage ─ sha256 per object ─ manifest.json ─ openssl aes-256-cbc
         │                                                              │
         │                                       local backup directory ─┤
         │                                                              ▼
         └────────────────────────────── scripts/backup_s3.py ── S3-compatible endpoint
                                              upload → re-read sizes
                                              download each artefact → compare sha256
```

- Transport: `boto3`, already a backend dependency. No `rclone` or AWS CLI is
  required on the host. `BACKUP_REMOTE` (rclone) remains supported.
- Every run ends with **remote read-back**: if an artefact cannot be downloaded
  and matched byte for byte, the run is reported as failed even though the
  upload call returned success.
- `manifest.objects` (also written as `objects.json`) holds the relative path and
  SHA-256 of every file in the storage volume, so the restore check compares
  files, not counts.

### Configuration

```bash
BACKUP_DIR=$HOME/.recto-backups
BACKUP_KEY_FILE=$HOME/.recto-backup.key
BACKUP_KEEP=7

BACKUP_S3_URI=s3://recto-backups/recto     # bucket + prefix
BACKUP_S3_ENDPOINT_URL=https://…           # omit for AWS S3
BACKUP_S3_REGION=us-east-1
BACKUP_S3_ACCESS_KEY=…
BACKUP_S3_SECRET_KEY=…

BACKUP_REQUIRE_OFFSITE=1    # fail the run when no off-host copy happened
BACKUP_S3_OBJECT_LOCK=1     # fail when the bucket cannot enforce immutability
```

Exit codes from the transport: `0` ok, `1` verification/integrity failure,
`2` usage, `3` remote unavailable or credentials missing. `backup_deploy.sh`
propagates `3`, so a scheduler records a failed run instead of a false success.

Bucket protection is requested, then reported: versioning is enabled when the
endpoint supports it, and object lock is inspected. `BACKUP_S3_OBJECT_LOCK=1`
turns "the bucket cannot prevent deletion" into a hard failure instead of a
footnote.

## Evidence — off-host copy and remote download

Run against `s3://recto-backups/recto` (an S3-compatible endpoint on
`127.0.0.1:59111`; see limitations):

```
uploaded object-hashes.txt (1316 bytes)
uploaded objects.json (1642 bytes)
uploaded storage.tgz.enc (53984 bytes)
uploaded manifest.json (2385 bytes)
off-host copy verified: s3://recto-backups/recto/recto-20261208-122005
OFFSITE_PROTECTION={"versioning": "Enabled (requested)", "object_lock": "unavailable: ClientError"}
off-host verification passed (download + sha256)
backup complete: 20261208-122005 (offsite: …)
manifest objects: 9  counts: {users 6, documents 9, pages 45, chunks 28, conversations 1, messages 2}
```

`last-success.json` therefore records a non-`none` `offsite` value, which is what
the monitor checks; a run without a destination records `offsite: none`.

## Evidence — restore from the copy

`scripts/restore_verify.sh` downloads the stamp from the bucket (it never reads
the local copy when `STAMP` and `BACKUP_S3_URI` are given), verifies every
artefact's SHA-256, and starts a throwaway stack on its own network and port
(`recto-restore-pg`, `-redis`, `-api`, `-worker`, port `58011`):

| Step | Observation |
|---|---|
| Remote download | 6 objects into a fresh directory |
| Artefact checksums | 4/4 verified |
| Object volume | 309 files extracted, every SHA-256 matched the manifest |
| Database | `pg_restore` into an isolated Postgres, row counts identical to the manifest |
| Readiness | `ready` 8 s after the API accepted connections (worker heartbeat present) |
| Document download | bytes fetched through the API matched the per-object hash |
| Grounded answer | 55.6 s, citations resolved to restored chunks |
| Conversation | persisted answer, citations and Markdown export intact |
| Ingest after restore | new upload reached `ready` in 6.1 s |
| Total | 71 s including the answer |

The worker is started as part of the restore because a deployment without one is
incomplete: a restore that leaves ingestion dead is not a working restore.

## Measured RPO and RTO

Synthetic dataset bounded by the free space on this machine (13 GiB at the time
of the run): 300 objects of 4 MiB plus their 300 document rows (1.2 GiB, 309
object hashes in total).

| Measurement | Value |
|---|---|
| Backup duration, 1.2 GiB / 309 objects | **44 s** (hash inventory, tar, AES-256-CBC, write) |
| Restore into an empty database | **15 s** |
| Service ready after restore starts | **23 s** |
| Full behavioural verification | 31 s (chat step skipped for this size) |
| Backup size | 1.2 GiB |

Interpretation: the achievable RTO for this data size is under a minute from a
local copy and is dominated by transfer time from a remote endpoint, which is
not something this host can measure. RPO is the schedule interval: the installed
agent runs daily at 03:00, so up to 24 h of documents can be lost, and the
monitor pages at 26 h without a success.

## Failure behaviour (all executed)

| Scenario | Command | Result |
|---|---|---|
| Missing credentials | unset `BACKUP_S3_ACCESS_KEY`/`SECRET_KEY`, `BACKUP_REQUIRE_OFFSITE=1` | exit **3**, `FAILED: … are not set`, local backup still written, failure recorded |
| Remote unreachable | endpoint `127.0.0.1:59112` | exit **3**, `FAILED: cannot reach the off-host endpoint (EndpointConnectionError)`, no traceback |
| Offsite required but not configured | `BACKUP_REQUIRE_OFFSITE=1` without a URI | exit **3**, `BACKUP_REQUIRE_OFFSITE=1 but BACKUP_S3_URI/BACKUP_REMOTE is unset` |
| Corrupted remote artefact | overwrite `db.dump.enc` in the bucket | `verify` exit **1** (`checksum mismatch`), restore refuses before touching Postgres |
| Interrupted upload / missing artefact | delete a remote artefact | `verify` exit **1**; the restore refuses; a stamp whose `offsite.json` is absent is never treated as a backup |

Because the local backup is written before the upload, an off-host failure keeps
a usable local copy while still reporting the run as failed. That is deliberate:
losing the remote copy must not also cost the local one.

## Limitations

- **No genuine off-host destination was available.** The endpoint used for every
  check above is an S3-compatible server on this machine. The transport, the
  read-back verification, the restore-from-remote path and the failure modes are
  real; surviving the loss of this host is **not** demonstrated.
- **Cross-host restore is same-host isolation.** The verification stack runs in
  separate containers, network and volumes, which proves the artefacts are
  sufficient to rebuild a working system. It does not prove recovery on new
  hardware, where image availability, DNS and secrets distribution are extra
  failure modes.
- **Immutability is not enforced here.** The local endpoint reports no object
  lock support, so `BACKUP_S3_OBJECT_LOCK=1` correctly fails; ransomware
  protection needs a bucket that supports retention.
- Restore verification reuses the same machine and Docker host, so an outage
  that breaks Docker also blocks the check. The monitor reports the age of the
  last successful verification for that reason (alert after 8 days).

## Reproducing

```bash
# back up and copy off-host
BACKUP_DIR=$HOME/.recto-backups BACKUP_KEY_FILE=$HOME/.recto-backup.key \
BACKUP_S3_URI=s3://<bucket>/<prefix> BACKUP_REQUIRE_OFFSITE=1 \
  scripts/backup_deploy.sh

# restore from the copy and prove it behaves
BACKUP_DIR=$HOME/.recto-backups BACKUP_KEY_FILE=$HOME/.recto-backup.key \
STAMP=<recto-YYYYMMDD-HHMMSS> BACKUP_S3_URI=s3://<bucket>/<prefix> \
  scripts/restore_verify.sh
```

`RESTORE_SKIP_CHAT=1` skips the model call for large restores and is recorded in
the report; the citation checks are then absent from `timings`.
