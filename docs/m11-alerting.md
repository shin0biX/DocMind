# M11 — Actionable alerting without a monitoring stack

Status: **implemented, scheduled on this host, and exercised against induced
failures.** Thresholds are defaults; every one is an environment variable.

## What it is

`scripts/monitor_alerts.py` is a single dependency-free check that turns the
state already on disk (backup records, restore report) and in the stack
(`/readyz`, `/metrics`, Postgres) into three outputs:

1. `alerts.json` — the machine-readable current state, rewritten each run;
2. a non-zero exit code when a critical alert exists, so any scheduler or
   systemd unit fails visibly;
3. optional Prometheus textfile metrics for hosts that do scrape with
   node_exporter, plus an optional webhook POST.

There is no Prometheus/Grafana/Alertmanager deployment. On a single-host
deployment the expensive part of alerting is the decision, not the transport.

## Checks

| Code | Severity | Condition |
|---|---|---|
| `backup_missing` | critical | no `last-success.json` |
| `backup_unreadable` | critical | `last-success.json` is not valid JSON |
| `backup_stale` | critical | last success older than `MONITOR_BACKUP_MAX_AGE_HOURS` (26) |
| `backup_offsite_missing` | critical | success recorded `offsite: none` while `MONITOR_REQUIRE_OFFSITE=1` |
| `backup_failed` | critical | `last-failure.json` is newer than the last success |
| `restore_unverified` | warning | no restore verification recorded |
| `restore_failed` | critical | last restore verification has `ok: false` |
| `restore_stale` | warning | last successful verification older than `MONITOR_RESTORE_MAX_AGE_HOURS` (192) |
| `api_unreachable` | critical | `/readyz` cannot be fetched |
| `api_5xx` | critical | `/readyz` returned 5xx |
| `readiness_not_ready` | critical | `/readyz` reports `not_ready` |
| `readiness_degraded` | warning | `/readyz` reports `degraded` |
| `worker_stale` | critical | worker state not `ok` or heartbeat older than `MONITOR_WORKER_MAX_AGE` (90 s) |
| `ingest_stuck` | critical | a document holds a processing lease older than `MONITOR_STUCK_MINUTES` (15) |
| `storage_gc_backlog` | warning | `MONITOR_GC_BACKLOG` (50) GC intents older than the same window |
| `disk_pressure` / `disk_critical` | warning / critical | free space below `MONITOR_DISK_FREE_GIB` (10), critical below half or ≥97% used |
| `api_error_rate` | warning / critical | 5xx share of requests since the previous run ≥ `MONITOR_ERROR_RATE_PERCENT` (5), critical at twice that |
| `database_unreachable` | critical | the Postgres probe fails |
| `metrics_unavailable` | warning | `/metrics` cannot be read (error rate is then unknown) |

Disk is judged by **free bytes**, not by the percentage that `df`-style maths
reports: on APFS `used/total` counts purgeable and shared blocks, so this machine
shows 92–94% used while 13 GiB are actually free. A percentage threshold would
page permanently and be ignored.

The error rate is a delta between runs, not a cumulative counter: a lifetime
average hides an outage that started ten minutes ago.

## Scheduling

```bash
MONITOR=1 BACKUP_DIR=/srv/recto/backups BACKUP_KEY_FILE=/etc/recto/backup.key \
  scripts/install_backup_schedule.sh
```

- macOS: `com.recto.monitor` launchd agent, every 900 s, logs to
  `$BACKUP_DIR/monitor.log`; the job's exit status reflects the alert state.
- Linux: `recto-monitor.timer` (every 15 min) → `recto-monitor.service`, config in
  `/etc/recto/monitor.env`.
- The installer prefers the project virtualenv interpreter, because the host's
  `python3` may be older. The script itself uses only the standard library and
  stays 3.9-compatible: a monitor that cannot start is worse than no monitor.

For hosts that do run Prometheus, `deploy/monitoring/recto.rules.yml` contains
equivalent rules (backup staleness, missing off-site copy, API down, 5xx share,
worker heartbeat, stuck lease) and `MONITOR_TEXTFILE_DIR` exports
`recto_backup_last_success_timestamp_seconds` and `recto_backup_offsite_ok`.

## Evidence

Healthy run on the production stack:

```
$ scripts/monitor_alerts.py
ok: all checks passed          # exit 0
```

Induced failures:

```
$ scripts/monitor_alerts.py --api http://127.0.0.1:58099
[CRITICAL] api_unreachable: /readyz unreachable (URLError)
[WARNING] metrics_unavailable: /metrics returned 0

# a document left with a 2-hour-old processing lease and 60 aged GC intents
[CRITICAL] ingest_stuck: 1 document(s) processing for over 15 min
[WARNING] storage_gc_backlog: 60 storage-GC intents older than 15 min    # exit 1

# backup state files
[CRITICAL] backup_stale: last successful backup is 40.0h old
[CRITICAL] backup_offsite_missing: latest backup was not copied off-host
[CRITICAL] backup_failed: backup failed at …: off-host S3 copy failed

# restore report
[CRITICAL] restore_failed: last restore verification failed: checksum mismatch for db.dump.enc
```

The launchd agent itself ran under `launchctl kickstart` and wrote both
`alerts.json` and the textfile metrics, which is how the scheduling path was
verified rather than assumed.

`backend/tests/test_backup_tooling.py` pins the decision logic: 16 tests cover
fresh/stale/missing/failed backup states, off-site requirement, restore
missing/failed/stale, counter deltas, unreachable metrics and free-space
thresholds.

## Limitations

- **No paging provider.** The webhook is a generic POST and has not been
  delivered to a real endpoint; on this host the signal is the exit code, the
  file and the log.
- `api_error_rate` is exercised by unit tests with synthetic counters, not by
  injecting 5xx into the live stack; a real outage was simulated through
  `api_unreachable` instead.
- The database check shells out to `docker exec`, because the database is not
  published on a host port. It needs the Docker CLI and the container name
  (`PG_CONTAINER`, default `docmind-postgres-1`).
- Thresholds are fixed defaults, not learned baselines; they are documented here
  and configurable, which is the right level of sophistication for one host.
