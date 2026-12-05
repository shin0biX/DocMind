#!/usr/bin/env bash
# Back up the database and the local file storage into one timestamped folder.
#
#   scripts/backup.sh                 # writes ./backups/docmind-<stamp>/
#   BACKUP_DIR=/mnt/disk scripts/backup.sh
#   BACKUP_KEEP=14 scripts/backup.sh  # keep the last 14 runs (default 7)
#
# With STORAGE_BACKEND=s3 the files live in the bucket, so only the database is dumped here and
# the script says so: back up the bucket with your provider's own snapshot tooling.
set -euo pipefail
cd "$(dirname "$0")/.."

env_val() {
  [ -f .env ] || return 0
  grep -E "^$1=" .env | tail -1 | cut -d= -f2-
}

DB_URL="${DATABASE_URL:-$(env_val DATABASE_URL)}"
if [ -z "${DB_URL}" ]; then
  echo "DATABASE_URL is not set (env or .env)" >&2
  exit 1
fi
PG_URL="${DB_URL/postgresql+asyncpg:/postgresql:}"

STORAGE_BACKEND="${STORAGE_BACKEND:-$(env_val STORAGE_BACKEND)}"
STORAGE_BACKEND="${STORAGE_BACKEND:-local}"
STORAGE_PATH="${STORAGE_LOCAL_PATH:-$(env_val STORAGE_LOCAL_PATH)}"
STORAGE_PATH="${STORAGE_PATH:-./data/storage}"

OUT_ROOT="${BACKUP_DIR:-./backups}"
KEEP="${BACKUP_KEEP:-7}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="$OUT_ROOT/docmind-$STAMP"

# pg_dump must be at least the server's major version. On Homebrew the newest installed one
# wins, which is usually right: an older pg_dump refuses to dump a newer server. PG_BIN overrides.
PG_BIN="${PG_BIN:-}"
if [ -z "$PG_BIN" ]; then
  for cand in $(ls -d /opt/homebrew/opt/postgresql@*/bin /usr/local/opt/postgresql@*/bin 2>/dev/null | sort -V -r); do
    if [ -x "$cand/pg_dump" ]; then PG_BIN="$cand"; break; fi
  done
fi
DUMP="${PG_BIN:+$PG_BIN/}pg_dump"
command -v "$DUMP" >/dev/null || { echo "pg_dump not found (set PG_BIN)" >&2; exit 1; }
mkdir -p "$OUT"

echo "database -> $OUT/docmind.dump ($("$DUMP" --version))"
# The pgvector extension is provisioned by the database image, not by the app. Excluding its DDL
# keeps the dump restorable by an app role that does not own the extension (pg_restore would
# otherwise try to DROP/COMMENT it and exit non-zero on a restore that actually succeeded).
"$DUMP" "$PG_URL" --format=custom --exclude-extension=vector --file="$OUT/docmind.dump"

FILES=0
if [ "$STORAGE_BACKEND" = "local" ]; then
  if [ -d "$STORAGE_PATH" ]; then
    echo "storage  -> $OUT/storage.tar.gz ($STORAGE_PATH)"
    tar -czf "$OUT/storage.tar.gz" -C "$STORAGE_PATH" .
    FILES="$(find "$STORAGE_PATH" -type f | wc -l | tr -d ' ')"
  else
    echo "storage  -> skipped (no directory at $STORAGE_PATH)"
  fi
else
  echo "storage  -> skipped (STORAGE_BACKEND=$STORAGE_BACKEND); snapshot the bucket separately"
fi

{
  echo "stamp=$STAMP"
  echo "created_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "storage_backend=$STORAGE_BACKEND"
  echo "storage_files=$FILES"
  echo "database_bytes=$(wc -c < "$OUT/docmind.dump" | tr -d ' ')"
  if [ -f "$OUT/storage.tar.gz" ]; then
    echo "storage_bytes=$(wc -c < "$OUT/storage.tar.gz" | tr -d ' ')"
    echo "storage_sha256=$(shasum -a 256 "$OUT/storage.tar.gz" | cut -d' ' -f1)"
  fi
} > "$OUT/manifest.txt"
cat "$OUT/manifest.txt"

# Keep the newest $KEEP runs; names sort chronologically. BSD head has no negative count, so
# work out how many old runs there are instead of using -n -K.
if [ "$KEEP" -gt 0 ]; then
  EXISTING="$(ls -1d "$OUT_ROOT"/docmind-* 2>/dev/null | sort || true)"
  TOTAL="$(printf '%s\n' "$EXISTING" | grep -c . || true)"
  if [ "${TOTAL:-0}" -gt "$KEEP" ]; then
    printf '%s\n' "$EXISTING" | head -n "$((TOTAL - KEEP))" | while read -r old; do
      [ -n "$old" ] || continue
      echo "pruning $old"
      rm -rf "$old"
    done
  fi
fi

echo "backup complete: $OUT"
