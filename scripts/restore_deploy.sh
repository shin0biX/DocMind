#!/usr/bin/env bash
# Restore a backup produced by scripts/backup_deploy.sh into an ISOLATED target.
#
#   scripts/restore_deploy.sh backups/recto-20261207-041500 recto_restore /tmp/restored-storage
#
# Refuses to touch the live database name, and never starts or stops the running
# stack. Verifies manifest checksums before restoring anything, then prints the
# row counts so they can be compared with the backup's manifest.
#
# Environment:
#   BACKUP_KEY_FILE     key used at backup time (required unless the manifest says unencrypted)
#   PG_CONTAINER        default docmind-postgres-1
#   PG_USER             default recto
#   VOLUME_IMAGE        image used for the tar extraction (default pgvector/pgvector:pg16)
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077

BACKUP_PATH="${1:?usage: restore_deploy.sh <backup-dir> <target-db> <target-storage-dir>}"
TARGET_DB="${2:?target database name required}"
TARGET_STORAGE="${3:?target storage directory required}"
PG_CONTAINER="${PG_CONTAINER:-docmind-postgres-1}"
PG_USER="${PG_USER:-recto}"
VOLUME_IMAGE="${VOLUME_IMAGE:-pgvector/pgvector:pg16}"

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
die() { log "RESTORE FAILED: $*" >&2; exit 1; }

[ -d "$BACKUP_PATH" ] || die "backup directory not found: $BACKUP_PATH"
[ -f "$BACKUP_PATH/manifest.json" ] || die "manifest.json missing"
case "$TARGET_DB" in
  recto|postgres|template0|template1) die "refusing to restore over protected database '$TARGET_DB'" ;;
esac

ENCRYPTED="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["encrypted"])' "$BACKUP_PATH/manifest.json")"
if [ "$ENCRYPTED" = "True" ]; then
  [ -n "${BACKUP_KEY_FILE:-}" ] && [ -r "${BACKUP_KEY_FILE}" ] || die "BACKUP_KEY_FILE is required for an encrypted backup"
fi

log "verifying checksums"
python3 - "$BACKUP_PATH" <<'PY'
import hashlib, json, os, sys
root = sys.argv[1]
manifest = json.load(open(os.path.join(root, "manifest.json")))
for art in manifest["artifacts"]:
    path = os.path.join(root, art["name"])
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != art["sha256"]:
        raise SystemExit(f"checksum mismatch for {art['name']}")
print(f"verified {len(manifest['artifacts'])} artifact(s)")
PY

WORK="$(mktemp -d "${TMPDIR:-/tmp}/recto-restore.XXXXXX")"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

decrypt() {
  if [ "$ENCRYPTED" = "True" ]; then
    openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass "file:${BACKUP_KEY_FILE}" -in "$1" -out "$2"
  else
    cp "$1" "$2"
  fi
}

DUMP_SRC="$BACKUP_PATH/db.dump"; [ -f "$DUMP_SRC.enc" ] && DUMP_SRC="$DUMP_SRC.enc"
TAR_SRC="$BACKUP_PATH/storage.tgz"; [ -f "$TAR_SRC.enc" ] && TAR_SRC="$TAR_SRC.enc"
decrypt "$DUMP_SRC" "$WORK/db.dump"
decrypt "$TAR_SRC" "$WORK/storage.tgz"

log "restoring database into '$TARGET_DB'"
# A previous drill instance may still hold a connection to the isolated target;
# terminating sessions is scoped to that database only (the live one is refused
# above), so it cannot disturb the running application.
docker exec "$PG_CONTAINER" psql -U "$PG_USER" -d postgres -tAc \
  "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = '$TARGET_DB' AND pid <> pg_backend_pid()" >/dev/null
docker exec "$PG_CONTAINER" psql -U "$PG_USER" -d postgres -v ON_ERROR_STOP=1 \
  -c "DROP DATABASE IF EXISTS \"$TARGET_DB\"" \
  -c "CREATE DATABASE \"$TARGET_DB\"" >/dev/null
docker exec -i "$PG_CONTAINER" pg_restore -U "$PG_USER" -d "$TARGET_DB" --no-owner --no-privileges < "$WORK/db.dump"

log "extracting objects into $TARGET_STORAGE"
mkdir -p "$TARGET_STORAGE"
tar -xzf "$WORK/storage.tgz" -C "$TARGET_STORAGE"

log "counts in restored database:"
docker exec "$PG_CONTAINER" psql -U "$PG_USER" -d "$TARGET_DB" -tAc "
  SELECT json_build_object(
    'users', (SELECT count(*) FROM users),
    'documents', (SELECT count(*) FROM documents),
    'pages', (SELECT count(*) FROM doc_pages),
    'chunks', (SELECT count(*) FROM chunks),
    'conversations', (SELECT count(*) FROM conversations),
    'messages', (SELECT count(*) FROM messages)
  )::text;"
log "objects restored: $(find "$TARGET_STORAGE" -type f | wc -l | tr -d ' ') file(s)"

log "restore complete into '$TARGET_DB' and $TARGET_STORAGE"
log "the API was NOT started; point an isolated instance at these resources to verify behaviour"
