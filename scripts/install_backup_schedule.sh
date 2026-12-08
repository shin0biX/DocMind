#!/usr/bin/env bash
# Install the nightly Recto backup schedule on this host.
#
#   BACKUP_DIR=~/.recto-backups BACKUP_KEY_FILE=~/.recto-backup.key \
#     scripts/install_backup_schedule.sh
#
# macOS -> launchd agent (com.recto.backup) in ~/Library/LaunchAgents
# Linux -> systemd timer (recto-backup.timer) in /etc/systemd/system
#
# The off-host copy is NOT configured here: set BACKUP_REMOTE (and
# BACKUP_REQUIRE_OFFSITE=1) in the schedule's environment once a remote exists.
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$HOME/.recto-backups}"
BACKUP_KEEP="${BACKUP_KEEP:-7}"
BACKUP_KEY_FILE="${BACKUP_KEY_FILE:-}"
# Prefer the project interpreter: the monitor needs 3.9-compatible syntax but a
# deployment host's `python3` may lack other stdlib behaviour, and the backup
# hooks import boto3 from the project venv.
if [ -z "${PYTHON:-}" ]; then
  if [ -x "$REPO_DIR/.venv/bin/python" ]; then
    PYTHON="$REPO_DIR/.venv/bin/python"
  else
    PYTHON="$(command -v python3 || true)"
  fi
fi

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
die() { log "ERROR: $*" >&2; exit 1; }

[ -n "$BACKUP_KEY_FILE" ] || die "BACKUP_KEY_FILE is required (encryption key file)"
[ -f "$BACKUP_KEY_FILE" ] || die "key file not found: $BACKUP_KEY_FILE"
[ -x "$REPO_DIR/scripts/backup_deploy.sh" ] || die "backup_deploy.sh is not executable"
mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"
case "$BACKUP_DIR" in "$HOME"/*) ;; *) log "WARN: $BACKUP_DIR is outside \$HOME";; esac

render() {
  local script_path="${3:-$REPO_DIR/scripts/backup_deploy.sh}"
  "$PYTHON" - "$1" "$2" "$script_path" "$BACKUP_DIR" "$BACKUP_KEEP" "$BACKUP_KEY_FILE" <<'PY'
import sys
src, dst, script, backup_dir, keep, key = sys.argv[1:7]
text = open(src).read()
for placeholder, value in {
    "__SCRIPT__": script,
    "__BACKUP_DIR__": backup_dir,
    "__BACKUP_KEEP__": keep,
    "__KEY_FILE__": key,
    "__PYTHON__": sys.executable,
}.items():
    text = text.replace(placeholder, value)
open(dst, "w").write(text)
PY
}

case "$(uname -s)" in
  Darwin)
    # A launchd agent has no Files-and-Folders consent for ~/Documents, so the
    # scheduler must not depend on the checkout: install a deployment copy.
    stage="$HOME/Library/Application Support/Recto"
    mkdir -p "$stage"
    install -m 0755 "$REPO_DIR/scripts/backup_deploy.sh" "$stage/backup_deploy.sh"
    log "staged backup script: $stage/backup_deploy.sh"
    target="$HOME/Library/LaunchAgents/com.recto.backup.plist"
    mkdir -p "$(dirname "$target")"
    render "$REPO_DIR/deploy/backup/com.recto.backup.plist" "$target" "$stage/backup_deploy.sh"
    if [ "${MONITOR:-0}" = "1" ]; then
      install -m 0755 "$REPO_DIR/scripts/monitor_alerts.py" "$stage/monitor_alerts.py"
      monitor_target="$HOME/Library/LaunchAgents/com.recto.monitor.plist"
      render "$REPO_DIR/deploy/monitoring/com.recto.monitor.plist" "$monitor_target" "$stage/monitor_alerts.py"
      launchctl unload "$monitor_target" 2>/dev/null || true
      launchctl load "$monitor_target"
      log "installed launchd monitor: $monitor_target (every 900s)"
    fi
    launchctl unload "$target" 2>/dev/null || true
    launchctl load "$target"
    log "installed launchd agent: $target (daily 03:00, logs in $BACKUP_DIR)"
    ;;
  Linux)
    [ "$(id -u)" = "0" ] || die "run as root (or via sudo) to install the systemd timer"
    command -v systemctl >/dev/null || die "systemd not available"
    stage="/usr/local/libexec/recto"
    install -d -m 0755 "$stage"
    install -m 0755 "$REPO_DIR/scripts/backup_deploy.sh" "$stage/backup_deploy.sh"
    log "staged backup script: $stage/backup_deploy.sh"
    render "$REPO_DIR/deploy/backup/recto-backup.service" /etc/systemd/system/recto-backup.service "$stage/backup_deploy.sh"
    if [ "${MONITOR:-0}" = "1" ]; then
      install -m 0755 "$REPO_DIR/scripts/monitor_alerts.py" "$stage/monitor_alerts.py"
      render "$REPO_DIR/deploy/monitoring/recto-monitor.service" /etc/systemd/system/recto-monitor.service "$stage/monitor_alerts.py"
      install -m 0644 "$REPO_DIR/deploy/monitoring/recto-monitor.timer" /etc/systemd/system/recto-monitor.timer
      if [ ! -f /etc/recto/monitor.env ]; then
        umask 077
        cat > /etc/recto/monitor.env <<EOF
BACKUP_DIR=$BACKUP_DIR
MONITOR_API_BASE=http://127.0.0.1:8000
MONITOR_REQUIRE_OFFSITE=1
# ALERT_WEBHOOK_URL=
EOF
      fi
      systemctl daemon-reload
      systemctl enable --now recto-monitor.timer
      log "installed systemd monitor timer: recto-monitor.timer (every 15min)"
    fi
    install -m 0644 "$REPO_DIR/deploy/backup/recto-backup.timer" /etc/systemd/system/recto-backup.timer
    mkdir -p /etc/recto
    if [ ! -f /etc/recto/backup.env ]; then
      umask 077
      cat > /etc/recto/backup.env <<EOF
BACKUP_DIR=$BACKUP_DIR
BACKUP_KEEP=$BACKUP_KEEP
BACKUP_KEY_FILE=$BACKUP_KEY_FILE
# BACKUP_REMOTE=s3:recto-backups
# BACKUP_REQUIRE_OFFSITE=1
EOF
      log "wrote /etc/recto/backup.env (edit to add BACKUP_REMOTE)"
    fi
    systemctl daemon-reload
    systemctl enable --now recto-backup.timer
    log "installed systemd timer: recto-backup.timer (daily 03:00)"
    systemctl list-timers recto-backup.timer --no-pager || true
    ;;
  *) die "unsupported platform: $(uname -s)" ;;
esac

log "verify with: ls -1 $BACKUP_DIR; cat $BACKUP_DIR/last-status.json"
