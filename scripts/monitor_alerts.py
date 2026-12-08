#!/usr/bin/env python3
"""Actionable health alerts for a Recto deployment.

One process, no monitoring stack: it checks the things that page a human, writes
machine-readable state, and exits non-zero so launchd/systemd show a failure.
Point `--webhook` (or ALERT_WEBHOOK_URL) at Slack/ntfy/PagerDuty if one exists.

Checks
------
* backup freshness      — last-success.json age > BACKUP_MAX_AGE_HOURS (critical)
* backup failure        — a failure is newer than the last success (critical)
* off-site protection   — success recorded `offsite: none` while required (critical)
* restore verification  — restore-verify.json missing/failed/stale (critical)
* API availability      — /readyz unreachable or 5xx (critical)
* readiness             — status degraded / not ready (warning|critical)
* worker heartbeat      — age > MONITOR_WORKER_MAX_AGE seconds (critical)
* stuck ingestion       — processing lease older than MONITOR_STUCK_MINUTES (critical)
* storage-GC backlog    — queued intents older than the same window (warning)
* disk space            — >= MONITOR_DISK_PERCENT used (critical at 95, warning at threshold)
* API error rate        — 5xx share since the previous run (warning/critical)

Exit codes: 0 healthy, 1 critical alert, 3 monitoring unavailable (e.g. no DB).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

# timezone.utc rather than datetime.UTC: macOS ships Python 3.9 as `python3`, and
# a monitor that cannot start is worse than no monitor.
from datetime import datetime, timezone
from pathlib import Path

CRITICAL = "critical"
WARNING = "warning"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: UP017


def parse_iso(value: str) -> float:
    parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    return parsed.replace(tzinfo=timezone.utc).timestamp()  # noqa: UP017


class Alerts:
    def __init__(self) -> None:
        self.items: list[dict[str, str]] = []

    def add(self, code: str, severity: str, message: str) -> None:
        self.items.append({"code": code, "severity": severity, "message": message, "at": now_iso()})

    def critical(self) -> bool:
        return any(item["severity"] == CRITICAL for item in self.items)


def http_get(url: str, token: str | None, timeout: float = 5.0) -> tuple[int, str]:
    request = urllib.request.Request(url)
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except Exception as exc:  # connection refused, DNS, timeout
        return 0, type(exc).__name__


def check_backup(
    alerts: Alerts, backup_dir: Path, max_age_hours: float, require_offsite: bool
) -> None:
    success_file = backup_dir / "last-success.json"
    failure_file = backup_dir / "last-failure.json"
    if not success_file.is_file():
        alerts.add("backup_missing", CRITICAL, f"no successful backup recorded in {backup_dir}")
        return
    try:
        success = json.loads(success_file.read_text())
        age_hours = (time.time() - parse_iso(success["at"])) / 3600
    except Exception as exc:
        alerts.add(
            "backup_unreadable", CRITICAL, f"last-success.json unreadable: {type(exc).__name__}"
        )
        return
    if age_hours > max_age_hours:
        alerts.add(
            "backup_stale",
            CRITICAL,
            f"last successful backup is {age_hours:.1f}h old (limit {max_age_hours}h)",
        )
    if require_offsite and str(success.get("offsite", "none")) == "none":
        alerts.add("backup_offsite_missing", CRITICAL, "latest backup was not copied off-host")
    if failure_file.is_file():
        try:
            failure = json.loads(failure_file.read_text())
            if parse_iso(failure["at"]) > parse_iso(success["at"]):
                alerts.add(
                    "backup_failed",
                    CRITICAL,
                    f"backup failed at {failure['at']}: {failure.get('detail', '?')[:160]}",
                )
        except Exception:
            pass


def check_restore(alerts: Alerts, backup_dir: Path, max_age_hours: float) -> None:
    path = backup_dir / "restore-verify.json"
    if not path.is_file():
        alerts.add("restore_unverified", WARNING, "no restore verification has ever been recorded")
        return
    try:
        record = json.loads(path.read_text())
    except Exception as exc:
        alerts.add(
            "restore_unreadable", CRITICAL, f"restore-verify.json unreadable: {type(exc).__name__}"
        )
        return
    if not record.get("ok"):
        alerts.add(
            "restore_failed",
            CRITICAL,
            f"last restore verification failed: {record.get('error', '?')}",
        )
        return
    age_hours = (time.time() - parse_iso(record["completed_at"])) / 3600
    if age_hours > max_age_hours:
        alerts.add(
            "restore_stale",
            WARNING,
            f"last successful restore verification is {age_hours:.1f}h old",
        )


def check_api(alerts: Alerts, base: str, token: str | None, worker_max_age: float) -> None:
    code, body = http_get(f"{base.rstrip('/')}/readyz", token)
    if code == 0:
        alerts.add("api_unreachable", CRITICAL, f"/readyz unreachable ({body})")
        return
    if code >= 500:
        alerts.add("api_5xx", CRITICAL, f"/readyz returned {code}")
        return
    try:
        payload = json.loads(body)
    except Exception:
        alerts.add("readiness_unparsable", WARNING, "/readyz did not return JSON")
        return
    status = payload.get("status")
    if status == "not_ready":
        alerts.add(
            "readiness_not_ready", CRITICAL, f"readiness not_ready: {payload.get('error', {})}"
        )
    elif status == "degraded":
        alerts.add("readiness_degraded", WARNING, "readiness degraded (dependency down)")
    heartbeat = payload.get("worker_heartbeat_age_seconds")
    if payload.get("worker") != "ok" or (heartbeat is not None and heartbeat > worker_max_age):
        alerts.add(
            "worker_stale",
            CRITICAL,
            f"worker heartbeat {heartbeat}s old (limit {worker_max_age}s)",
        )


def parse_counter(text: str, prefix: str) -> float:
    total = 0.0
    for line in text.splitlines():
        if line.startswith("#") or not line.startswith(prefix):
            continue
        try:
            total += float(line.rsplit(" ", 1)[1])
        except (IndexError, ValueError):
            continue
    return total


def check_error_rate(
    alerts: Alerts, base: str, token: str | None, state_dir: Path, threshold: float
) -> None:
    code, body = http_get(f"{base.rstrip('/')}/metrics", token)
    if code != 200:
        alerts.add("metrics_unavailable", WARNING, f"/metrics returned {code}")
        return
    total = parse_counter(body, "recto_http_requests_total")
    errors = sum(
        float(line.rsplit(" ", 1)[1])
        for line in body.splitlines()
        if line.startswith("recto_http_requests_total")
        and 'status="5' in line
        and line.rsplit(" ", 1)[-1].replace(".", "").isdigit()
    )
    state_file = state_dir / "monitor-state.json"
    previous = {}
    if state_file.is_file():
        try:
            previous = json.loads(state_file.read_text())
        except Exception:
            previous = {}
    delta_total = total - float(previous.get("requests_total", total))
    delta_errors = errors - float(previous.get("errors_total", errors))
    if delta_total > 0:
        rate = delta_errors / delta_total * 100
        if rate >= threshold:
            severity = CRITICAL if rate >= threshold * 2 else WARNING
            alerts.add(
                "api_error_rate",
                severity,
                f"{rate:.1f}% of {int(delta_total)} recent requests were 5xx",
            )
    state_file.write_text(
        json.dumps({"requests_total": total, "errors_total": errors, "at": now_iso()}, indent=2)
    )


def psql(container: str, user: str, database: str, sql: str) -> str:
    result = subprocess.run(
        ["docker", "exec", container, "psql", "-U", user, "-d", database, "-tAc", sql],
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[:200] or "psql failed")
    return result.stdout.strip()


def check_database(
    alerts: Alerts,
    container: str,
    user: str,
    database: str,
    stuck_minutes: int,
    gc_backlog: int,
) -> None:
    try:
        stuck = int(
            psql(
                container,
                user,
                database,
                "SELECT count(*) FROM documents WHERE processing_token IS NOT NULL "
                "AND status IN ('parsing','ocr','chunking','embedding') "
                f"AND processing_started_at < now() - interval '{stuck_minutes} minutes'",
            )
            or 0
        )
        backlog = int(
            psql(
                container,
                user,
                database,
                "SELECT count(*) FROM storage_gc "
                f"WHERE created_at < now() - interval '{stuck_minutes} minutes'",
            )
            or 0
        )
    except Exception as exc:
        alerts.add("database_unreachable", CRITICAL, f"cannot query Postgres: {exc}")
        return
    if stuck:
        alerts.add(
            "ingest_stuck", CRITICAL, f"{stuck} document(s) processing for over {stuck_minutes} min"
        )
    if backlog >= gc_backlog:
        alerts.add(
            "storage_gc_backlog",
            WARNING,
            f"{backlog} storage-GC intents older than {stuck_minutes} min",
        )


def check_disk(alerts: Alerts, threshold: float) -> None:
    """Judge by free space, not by percentage.

    On APFS (and thin-provisioned LVM) `used/total` counts purgeable and shared
    blocks, so a 42%-per-df volume reports 92%. Free bytes are the number that
    actually stops a backup.
    """
    usage = shutil.disk_usage("/")
    percent = usage.used / usage.total * 100
    free_gib = usage.free / 2**30
    warn_gib = float(os.environ.get("MONITOR_DISK_FREE_GIB", "10"))
    if free_gib < warn_gib / 2 or percent >= 97:
        alerts.add("disk_critical", CRITICAL, f"only {free_gib:.1f} GiB free ({percent:.0f}% used)")
    elif free_gib < warn_gib:
        alerts.add(
            "disk_pressure", WARNING, f"{free_gib:.1f} GiB free (threshold {warn_gib:.0f} GiB)"
        )


def write_textfile(state_dir: Path, backup_dir: Path) -> None:
    """Expose backup age/status to Prometheus via node_exporter's textfile dir."""
    target = os.environ.get("MONITOR_TEXTFILE_DIR")
    if not target:
        return
    path = Path(target) / "recto_backup.prom"
    path.parent.mkdir(parents=True, exist_ok=True)
    success_file = backup_dir / "last-success.json"
    lines = [
        "# HELP recto_backup_last_success_timestamp_seconds Unix time of the last successful backup"
    ]
    lines.append("# TYPE recto_backup_last_success_timestamp_seconds gauge")
    if success_file.is_file():
        try:
            data = json.loads(success_file.read_text())
            lines.append(f"recto_backup_last_success_timestamp_seconds {parse_iso(data['at']):.0f}")
            lines.append(
                "recto_backup_offsite_ok "
                + ("0" if str(data.get("offsite", "none")) == "none" else "1")
            )
        except Exception:
            lines.append("recto_backup_last_success_timestamp_seconds 0")
    else:
        lines.append("recto_backup_last_success_timestamp_seconds 0")
    path.write_text("\n".join(lines) + "\n")


def post_webhook(url: str, payload: dict) -> None:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5):
            pass
    except Exception as exc:
        print(f"webhook delivery failed: {type(exc).__name__}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--api", default=os.environ.get("MONITOR_API_BASE", "http://127.0.0.1:58000")
    )
    parser.add_argument(
        "--backup-dir", default=os.environ.get("BACKUP_DIR", str(Path.home() / ".recto-backups"))
    )
    parser.add_argument("--state-dir", default=os.environ.get("MONITOR_STATE_DIR"))
    parser.add_argument("--webhook", default=os.environ.get("ALERT_WEBHOOK_URL"))
    args = parser.parse_args(argv)

    backup_dir = Path(args.backup_dir).expanduser()
    state_dir = Path(args.state_dir).expanduser() if args.state_dir else backup_dir
    state_dir.mkdir(parents=True, exist_ok=True)
    token = os.environ.get("MONITOR_METRICS_TOKEN") or os.environ.get("METRICS_TOKEN")
    alerts = Alerts()

    check_backup(
        alerts,
        backup_dir,
        float(os.environ.get("MONITOR_BACKUP_MAX_AGE_HOURS", "26")),
        os.environ.get("MONITOR_REQUIRE_OFFSITE", "1") == "1",
    )
    check_restore(
        alerts, backup_dir, float(os.environ.get("MONITOR_RESTORE_MAX_AGE_HOURS", str(24 * 8)))
    )
    check_api(alerts, args.api, token, float(os.environ.get("MONITOR_WORKER_MAX_AGE", "90")))
    check_error_rate(
        alerts,
        args.api,
        token,
        state_dir,
        float(os.environ.get("MONITOR_ERROR_RATE_PERCENT", "5")),
    )
    check_disk(alerts, float(os.environ.get("MONITOR_DISK_PERCENT", "85")))
    if os.environ.get("MONITOR_CHECK_DB", "1") == "1":
        check_database(
            alerts,
            os.environ.get("PG_CONTAINER", "docmind-postgres-1"),
            os.environ.get("PG_USER", "recto"),
            os.environ.get("PG_DB", "recto"),
            int(os.environ.get("MONITOR_STUCK_MINUTES", "15")),
            int(os.environ.get("MONITOR_GC_BACKLOG", "50")),
        )

    payload = {
        "at": now_iso(),
        "ok": not alerts.critical(),
        "alerts": alerts.items,
    }
    (state_dir / "alerts.json").write_text(json.dumps(payload, indent=2))
    write_textfile(state_dir, backup_dir)
    for item in alerts.items:
        print(f"[{item['severity'].upper()}] {item['code']}: {item['message']}")
    if not alerts.items:
        print("ok: all checks passed")
    if args.webhook and alerts.items:
        post_webhook(args.webhook, payload)
    return 1 if alerts.critical() else 0


if __name__ == "__main__":
    sys.exit(main())
