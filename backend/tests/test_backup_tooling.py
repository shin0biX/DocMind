"""Unit tests for the M11 backup and monitoring tooling.

These are the pure parts of `scripts/backup_s3.py` and `scripts/monitor_alerts.py`
— URI parsing, checksums, alert decisions and counter maths. The end-to-end
paths (upload/download/restore) need a live bucket and Postgres, and are covered
by the recorded drill in docs/m11-backup-offsite.md.
"""

from __future__ import annotations

import importlib.util
import json
import time
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


backup_s3 = _load("backup_s3")
monitor = _load("monitor_alerts")


# --- backup_s3 --------------------------------------------------------------


def test_parse_uri_splits_bucket_and_prefix():
    assert backup_s3.parse_uri("s3://recto-backups/recto/daily") == ("recto-backups", "recto/daily")
    assert backup_s3.parse_uri("s3://recto-backups") == ("recto-backups", "")


@pytest.mark.parametrize("uri", ["https://bucket/x", "s3://", "file:///tmp/x"])
def test_parse_uri_rejects_non_s3(uri):
    with pytest.raises(SystemExit):
        backup_s3.parse_uri(uri)


def test_sha256_file_matches_hashlib(tmp_path):
    import hashlib

    target = tmp_path / "blob"
    payload = b"recto" * 1000
    target.write_bytes(payload)
    assert backup_s3.sha256_file(target) == hashlib.sha256(payload).hexdigest()


def test_manifest_artifacts_reads_name_to_digest(tmp_path):
    (tmp_path / "manifest.json").write_text(
        json.dumps({"artifacts": [{"name": "db.dump.enc", "sha256": "ab"}]})
    )
    assert backup_s3.manifest_artifacts(tmp_path) == {"db.dump.enc": "ab"}


def test_unreachable_classifies_transport_errors():
    assert backup_s3._unreachable(ConnectionRefusedError("nope"))
    assert backup_s3._unreachable(TimeoutError())
    assert not backup_s3._unreachable(ValueError("bad prefix"))


# --- monitor_alerts ---------------------------------------------------------


def _iso(offset_seconds: float = 0) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + offset_seconds))


def _codes(alerts) -> list[str]:
    return [item["code"] for item in alerts.items]


def test_check_backup_missing_is_critical(tmp_path):
    alerts = monitor.Alerts()
    monitor.check_backup(alerts, tmp_path, 26, True)
    assert _codes(alerts) == ["backup_missing"]
    assert alerts.critical()


def test_check_backup_offsite_and_failure(tmp_path):
    alerts = monitor.Alerts()
    (tmp_path / "last-success.json").write_text(json.dumps({"at": _iso(-3600), "offsite": "none"}))
    (tmp_path / "last-failure.json").write_text(
        json.dumps({"at": _iso(-60), "detail": "off-host S3 copy failed"})
    )
    monitor.check_backup(alerts, tmp_path, 26, True)
    assert set(_codes(alerts)) == {"backup_offsite_missing", "backup_failed"}
    assert alerts.critical()


def test_check_backup_fresh_offsite_passes(tmp_path):
    alerts = monitor.Alerts()
    (tmp_path / "last-success.json").write_text(
        json.dumps({"at": _iso(-600), "offsite": "s3://b/p/recto-1"})
    )
    monitor.check_backup(alerts, tmp_path, 26, True)
    assert alerts.items == []


def test_check_backup_stale_is_critical(tmp_path):
    alerts = monitor.Alerts()
    (tmp_path / "last-success.json").write_text(
        json.dumps({"at": _iso(-40 * 3600), "offsite": "s3://b/p/recto-1"})
    )
    monitor.check_backup(alerts, tmp_path, 26, True)
    # A backup older than the RPO window is a page-worthy condition, not a note.
    assert _codes(alerts) == ["backup_stale"]
    assert alerts.critical()


def test_check_restore_states(tmp_path):
    alerts = monitor.Alerts()
    monitor.check_restore(alerts, tmp_path, 24)
    assert _codes(alerts) == ["restore_unverified"]

    alerts = monitor.Alerts()
    (tmp_path / "restore-verify.json").write_text(json.dumps({"ok": False, "error": "boom"}))
    monitor.check_restore(alerts, tmp_path, 24)
    assert _codes(alerts) == ["restore_failed"]
    assert alerts.critical()

    alerts = monitor.Alerts()
    (tmp_path / "restore-verify.json").write_text(
        json.dumps({"ok": True, "completed_at": _iso(-3600)})
    )
    monitor.check_restore(alerts, tmp_path, 24)
    assert alerts.items == []

    alerts = monitor.Alerts()
    (tmp_path / "restore-verify.json").write_text(
        json.dumps({"ok": True, "completed_at": _iso(-48 * 3600)})
    )
    monitor.check_restore(alerts, tmp_path, 24)
    assert _codes(alerts) == ["restore_stale"]


def test_parse_counter_sums_labelled_series():
    body = """# HELP recto_http_requests_total requests
recto_http_requests_total{route="/a",status="200"} 10
recto_http_requests_total{route="/b",status="500"} 3
other_metric{route="/c"} 99
"""
    assert monitor.parse_counter(body, "recto_http_requests_total") == 13


def test_check_error_rate_uses_deltas(monkeypatch, tmp_path):
    metrics = {
        "first": (
            200,
            (
                'recto_http_requests_total{status="200"} 100\n'
                'recto_http_requests_total{status="500"} 1\n'
            ),
        ),
        "second": (
            200,
            (
                'recto_http_requests_total{status="200"} 120\n'
                'recto_http_requests_total{status="500"} 19\n'
            ),
        ),
    }
    calls: list[str] = []

    def fake_get(url, token, timeout=5.0):
        calls.append(url)
        return metrics["first" if len(calls) == 1 else "second"]

    monkeypatch.setattr(monitor, "http_get", fake_get)
    alerts = monitor.Alerts()
    monitor.check_error_rate(alerts, "http://api", None, tmp_path, 5)
    assert alerts.items == []  # first run only seeds the baseline
    monitor.check_error_rate(alerts, "http://api", None, tmp_path, 5)
    assert _codes(alerts) == ["api_error_rate"]
    assert alerts.critical()  # 18/38 is well past twice the threshold


def test_check_error_rate_ignores_unreachable_metrics(monkeypatch, tmp_path):
    monkeypatch.setattr(monitor, "http_get", lambda *a, **k: (0, "URLError"))
    alerts = monitor.Alerts()
    monitor.check_error_rate(alerts, "http://api", None, tmp_path, 5)
    assert _codes(alerts) == ["metrics_unavailable"]
    assert not alerts.critical()


def test_check_disk_judges_free_space(monkeypatch):
    class Usage:
        total = 100 * 2**30
        used = 92 * 2**30
        free = 1 * 2**30

    monkeypatch.setattr(monitor.shutil, "disk_usage", lambda _p: Usage())
    alerts = monitor.Alerts()
    monitor.check_disk(alerts, 85)
    assert _codes(alerts) == ["disk_critical"]

    Usage.free = 5 * 2**30
    Usage.used = 95 * 2**30
    alerts = monitor.Alerts()
    monitor.check_disk(alerts, 85)
    assert _codes(alerts) == ["disk_pressure"]
    assert not alerts.critical()
