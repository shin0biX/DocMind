# M10 — Backup automation

`scripts/backup_deploy.sh` backs up a containerised deployment:

* PostgreSQL: `docker exec <pg> pg_dump -Fc` (consistent custom-format dump).
* Objects: `tar -czf` of the `docmind_appdata` volume's `/data/storage`
  directory, run in a throw-away container with the volume mounted read-only.
  The archive root is `storage` **contents**, so a restore lands objects at
  `<storage>/<user>/<doc>.ext` (this was found and fixed during the drill).
* Metadata: `manifest.json` with counts (users, documents, pages, chunks,
  conversations, messages) and `sha256` + size for every artefact.
* Encryption: `openssl enc -aes-256-cbc -salt -pbkdf2 -iter 200000` with
  `BACKUP_KEY_FILE` (mode 600, outside the repo). `BACKUP_NO_ENCRYPT=1` exists
  for local-only drills.
* Retention: `BACKUP_KEEP` (default 7); older runs are removed, newest kept.
* Locking: `mkdir` lock with PID; a second concurrent run exits 2 instead of
  overlapping.
* Status: `last-success.json` / `last-failure.json` with timestamp, stamp and
  detail, so monitoring can alert on age or on failure without parsing logs.
* Off-host hook: `BACKUP_REMOTE` (rclone destination) and
  `BACKUP_REQUIRE_OFFSITE=1` to fail the run when the copy did not happen.

## 1. Executed runs

```bash
BACKUP_DIR="$HOME/.recto-m10-backups" \
BACKUP_KEY_FILE="$HOME/.recto-backup.key" \
  scripts/backup_deploy.sh
```

Observed output (one run):

```
starting backup 20261207-100746
database dump: 55632 bytes
object archive: 46048 bytes
counts: {"users":4,"documents":8,"pages":35,"chunks":23,"conversations":0,"messages":0}
encrypted with aes-256-cbc (pbkdf2, 200k iterations)
wrote …/recto-20261207-100746
WARNING: no off-host destination configured (BACKUP_REMOTE unset); this copy is on the same host
backup complete: 20261207-100746 (offsite: none)
```

Manifest contains exactly two artefacts (`db.dump.enc`, `storage.tgz.enc`) —
`manifest.json` itself is excluded from the checksum list, which previously
made verification fail against its own hash.

## 2. Retention

Run with `BACKUP_KEEP=2`:

```
retention: removed recto-20261207-094421
retention: removed recto-20261207-094209
retention: removed recto-20261207-094130
backup complete: 20261207-100846
```

Remaining backups: 2. Retention works and never deletes the run just written.

## 3. Failure visibility

With Postgres stopped:

```
exit=1
BACKUP FAILED: unexpected error on line 71
```

`last-failure.json`:

```json
{"ok": false, "at": "2026-12-07T04:38:47Z", "detail": "unexpected error on line 71"}
```

Preflight failures (`docker` missing, container/volume absent, unreadable key)
also write `last-failure.json` and exit 1. A successful run afterwards updates
`last-success.json`; the failure file remains until the next failure, so both
recency values are available to monitoring.

## 4. Scheduling

`scripts/install_backup_schedule.sh` installs a nightly 03:00 job:

* **macOS**: launchd agent `com.recto.backup`
  (`deploy/backup/com.recto.backup.plist`), logs to
  `$BACKUP_DIR/scheduler.log` / `scheduler.err.log`.
* **Linux**: `recto-backup.service` + `recto-backup.timer`
  (`deploy/backup/*`), `Persistent=true` so a missed run catches up, with
  `/etc/recto/backup.env` for `BACKUP_DIR`, `BACKUP_KEEP`, `BACKUP_KEY_FILE`
  and the optional remote settings.

Both platforms install a **deployment copy** of the backup script outside the
checkout (`~/Library/Application Support/Recto/` on macOS,
`/usr/local/libexec/recto/` on Linux). This is required on macOS: a launchd
agent has no Files-and-Folders consent for `~/Documents`, and pointing it at the
repository produced `Operation not permitted`. The staged copy is re-installed
whenever the schedule is re-installed, so an upgrade must re-run the installer.

### Demonstrated scheduled run

```
$ launchctl list | grep recto
-  0  com.recto.backup
$ launchctl kickstart -k gui/$UID/com.recto.backup
backups_before=3 after=4
```

The fourth backup (`recto-20261207-100746`) was produced by the launchd job, not
by an interactive shell, and `last-success.json` was updated to that timestamp.
`StartCalendarInterval` runs daily at 03:00 and `RunAtLoad` is false.

## 5. Off-host copy — BLOCKED

No off-host destination exists in this environment: no rclone remote, no S3
bucket and no credentials were provided, and the milestone forbids inventing
one. The workflow is implemented (`BACKUP_REMOTE`, `BACKUP_REQUIRE_OFFSITE=1`,
`rclone copy` with failure propagation) and unit-syntax-checked, but **no
off-host copy has been performed**.

Remaining setup requirement:

1. Provision a remote (S3-compatible bucket, or any rclone remote) with
   versioning and an object-lock/immutability policy if available.
2. `rclone config` on the host, then set `BACKUP_REMOTE=<remote>:<path>` and
   `BACKUP_REQUIRE_OFFSITE=1` in the schedule environment.
3. Run `scripts/backup_deploy.sh` once and confirm `offsite:` reports the
   remote, then verify a download from the remote and check `sha256` against
   `manifest.json`.
4. Add an age alert on `last-success.json` (for example > 26 h) to the
   monitoring system.

Until step 3 succeeds, the RPO of 24 h cannot be claimed: a host loss would take
the only copy with it. This is the main reason M10 is **not** Ready.

## 6. What is not backed up

* Redis: treated as ephemeral (rate-limit counters, progress pub/sub, worker
  heartbeat, arq queue). No durable state depends on it; leases live in
  Postgres.
* Derived artefacts: preview PDFs are regenerated/cached, not required for
  recovery (the storage archive includes them only when present).
* Configuration/secrets: the encryption key must be stored separately (a
  password manager or KMS). Losing `BACKUP_KEY_FILE` makes every encrypted
  backup unrecoverable — this is intentional and must be covered by key
  rotation policy.
