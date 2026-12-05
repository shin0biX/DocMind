#!/usr/bin/env bash
# Restore a backup made by scripts/backup.sh.
#
#   scripts/restore.sh backups/docmind-20261205-101500 --target postgresql://user:pass@host/db --yes
#   scripts/restore.sh backups/docmind-20261205-101500 --target ... --yes --with-storage
#
# --target is required and must differ from the configured DATABASE_URL: restoring over the live
# database by accident is exactly the mistake this guard exists to prevent. Point it at a scratch
# database to verify a backup, or at a stopped-then-recreated one in a real recovery.
set -euo pipefail
cd "$(dirname "$0")/.."

env_val() {
  [ -f .env ] || return 0
  grep -E "^$1=" .env | tail -1 | cut -d= -f2-
}

DIR="${1:-}"
shift || true
TARGET=""
CONFIRM=""
WITH_STORAGE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:-}"; shift 2 ;;
    --yes) CONFIRM="yes"; shift ;;
    --with-storage) WITH_STORAGE="yes"; shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [ -z "$DIR" ] || [ -z "$TARGET" ] || [ -z "$CONFIRM" ]; then
  echo "usage: scripts/restore.sh <backup-dir> --target <postgres-url> --yes [--with-storage]" >&2
  exit 2
fi
[ -f "$DIR/docmind.dump" ] || { echo "no docmind.dump in $DIR" >&2; exit 1; }

LIVE="${DATABASE_URL:-$(env_val DATABASE_URL)}"
LIVE="${LIVE/postgresql+asyncpg:/postgresql:}"
if [ -n "$LIVE" ] && [ "$TARGET" = "$LIVE" ]; then
  echo "refusing to restore over the configured live database; pass a different target" >&2
  exit 1
fi

PG_BIN="${PG_BIN:-}"
if [ -z "$PG_BIN" ]; then
  for cand in $(ls -d /opt/homebrew/opt/postgresql@*/bin /usr/local/opt/postgresql@*/bin 2>/dev/null | sort -V -r); do
    if [ -x "$cand/pg_restore" ]; then PG_BIN="$cand"; break; fi
  done
fi
RESTORE="${PG_BIN:+$PG_BIN/}pg_restore"
PSQL="${PG_BIN:+$PG_BIN/}psql"
command -v "$RESTORE" >/dev/null || { echo "pg_restore not found (set PG_BIN)" >&2; exit 1; }

# chunk embeddings are a pgvector column, and the dump's CREATE EXTENSION fails for a non-superuser
# app role. Make sure the type exists before restoring instead of leaving a half-built database.
for ext in vector; do
  if ! "$PSQL" "$TARGET" -At -c "SELECT 1 FROM pg_extension WHERE extname = '$ext'" 2>/dev/null | grep -q 1; then
    if ! "$PSQL" "$TARGET" -c "CREATE EXTENSION IF NOT EXISTS $ext" >/dev/null 2>&1; then
      echo "target is missing the '$ext' extension and this role cannot create it." >&2
      echo "As a superuser on the target server, run:  CREATE EXTENSION IF NOT EXISTS $ext;" >&2
      echo "then run this restore again. Nothing has been changed." >&2
      exit 1
    fi
  fi
done

echo "restoring $DIR/docmind.dump -> target"
# --clean --if-exists makes this repeatable; --no-owner keeps roles from the source out of the way.
"$RESTORE" --dbname="$TARGET" --clean --if-exists --no-owner --no-privileges "$DIR/docmind.dump"

if [ "$WITH_STORAGE" = "yes" ]; then
  [ -f "$DIR/storage.tar.gz" ] || { echo "no storage.tar.gz in $DIR" >&2; exit 1; }
  STORAGE_PATH="${STORAGE_LOCAL_PATH:-$(env_val STORAGE_LOCAL_PATH)}"
  STORAGE_PATH="${STORAGE_PATH:-./data/storage}"
  echo "extracting files -> $STORAGE_PATH"
  mkdir -p "$STORAGE_PATH"
  tar -xzf "$DIR/storage.tar.gz" -C "$STORAGE_PATH"
fi

if command -v "$PSQL" >/dev/null; then
  echo "row counts after restore:"
  "$PSQL" "$TARGET" -At -F ' ' -c \
    "SELECT 'users', count(*) FROM users UNION ALL SELECT 'documents', count(*) FROM documents
     UNION ALL SELECT 'chunks', count(*) FROM chunks UNION ALL SELECT 'messages', count(*) FROM messages"
fi

echo "restore complete (pgvector must already exist in the target; see the check above)"
