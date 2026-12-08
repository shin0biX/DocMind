#!/usr/bin/env bash
# Back up a containerised Recto deployment: PostgreSQL dump + the object volume,
# in one consistent folder, optionally encrypted, optionally copied off-host.
#
#   scripts/backup_deploy.sh
#   BACKUP_KEY_FILE=~/.recto-backup.key scripts/backup_deploy.sh
#   BACKUP_REMOTE=s3:recto-backups BACKUP_REQUIRE_OFFSITE=1 scripts/backup_deploy.sh
#
# Environment:
#   BACKUP_DIR            destination on this host            (default ./backups)
#   BACKUP_KEEP           runs to retain                      (default 7)
#   BACKUP_KEY_FILE       openssl key file; enables encryption at rest
#                         (required unless BACKUP_NO_ENCRYPT=1)
#   BACKUP_NO_ENCRYPT     "1" stores plaintext artefacts (local dev only)
#   BACKUP_REMOTE         rclone destination, e.g. s3:bucket/recto
#   BACKUP_REQUIRE_OFFSITE "1" fails the run when no remote copy happened
#   PG_CONTAINER          postgres container            (default docmind-postgres-1)
#   PG_USER / PG_DB       credentials                     (default recto / recto)
#   STORAGE_VOLUME        docker volume holding objects   (default docmind_appdata)
#   DOCKER_PLATFORM_IMAGE image with tar+coreutils for the volume copy
#                         (default pgvector/pgvector:pg16)
#
# Exit codes: 0 ok · 1 preflight/backup failure · 2 already running
#             3 off-host copy required but unavailable
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077

BACKUP_DIR="${BACKUP_DIR:-./backups}"
KEEP="${BACKUP_KEEP:-7}"
PG_CONTAINER="${PG_CONTAINER:-docmind-postgres-1}"
PG_USER="${PG_USER:-recto}"
PG_DB="${PG_DB:-recto}"
STORAGE_VOLUME="${STORAGE_VOLUME:-docmind_appdata}"
VOLUME_IMAGE="${VOLUME_IMAGE:-pgvector/pgvector:pg16}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="$BACKUP_DIR/recto-$STAMP"
LOCK="$BACKUP_DIR/.backup.lock"
TMP="$BACKUP_DIR/.tmp-$STAMP"

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
fail() {
  log "BACKUP FAILED: $*" >&2
  # Monitoring reads last-failure.json / last-success.json; a preflight abort
  # must leave the same evidence as a failure in the middle of the run.
  write_status 0 "$*"
}

mkdir -p "$BACKUP_DIR"

# One run at a time. A stale lock (>6h) is reported, never deleted implicitly.
if ! mkdir "$LOCK" 2>/dev/null; then
  holder="$(cat "$LOCK/pid" 2>/dev/null || echo unknown)"
  age=$(( $(date +%s) - $(stat -f %m "$LOCK" 2>/dev/null || stat -c %Y "$LOCK" 2>/dev/null || date +%s) ))
  fail "another backup is running (pid $holder, lock age ${age}s); refusing to overlap"
  exit 2
fi
echo $$ > "$LOCK/pid"
cleanup() { rm -rf "$TMP"; rm -rf "$LOCK"; }
trap cleanup EXIT

write_status() {
  local ok="$1" detail="$2"
  python3 - "$BACKUP_DIR" "$ok" "$detail" <<'PY'
import json, sys, time
out, ok, detail = sys.argv[1], sys.argv[2] == "1", sys.argv[3]
payload = {"ok": ok, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "detail": detail}
name = "last-success.json" if ok else "last-failure.json"
with open(f"{out}/{name}", "w") as fh:
    json.dump(payload, fh, indent=2)
PY
}

on_error() {
  fail "unexpected error on line $LINENO"
  write_status 0 "unexpected error on line $LINENO"
}
trap on_error ERR

# --- preflight ---------------------------------------------------------------
command -v docker >/dev/null || { fail "docker not found"; exit 1; }
docker inspect "$PG_CONTAINER" >/dev/null 2>&1 || { fail "postgres container $PG_CONTAINER not found"; exit 1; }
if [ "${BACKUP_NO_ENCRYPT:-0}" != "1" ] && [ -z "${BACKUP_KEY_FILE:-}" ]; then
  fail "BACKUP_KEY_FILE is required (or BACKUP_NO_ENCRYPT=1 for local-only runs)"
  exit 1
fi
if [ -n "${BACKUP_KEY_FILE:-}" ] && [ ! -r "${BACKUP_KEY_FILE}" ]; then
  fail "BACKUP_KEY_FILE is not readable"
  exit 1
fi
docker volume inspect "$STORAGE_VOLUME" >/dev/null 2>&1 || { fail "volume $STORAGE_VOLUME not found"; exit 1; }

mkdir -p "$TMP"
log "starting backup $STAMP"

# --- database ---------------------------------------------------------------
docker exec "$PG_CONTAINER" pg_dump -U "$PG_USER" -d "$PG_DB" -Fc > "$TMP/db.dump"
log "database dump: $(wc -c < "$TMP/db.dump" | tr -d ' ') bytes"

# --- objects -----------------------------------------------------------------
docker run --rm \
  -v "$STORAGE_VOLUME":/data:ro \
  -v "$TMP":/out \
  --entrypoint tar "$VOLUME_IMAGE" -czf /out/storage.tgz -C /data/storage .
log "object archive: $(wc -c < "$TMP/storage.tgz" | tr -d ' ') bytes"

# --- counts (what a restore must reproduce) ----------------------------------
counts() {
  docker exec "$PG_CONTAINER" psql -U "$PG_USER" -d "$PG_DB" -tAc "
    SELECT json_build_object(
      'users', (SELECT count(*) FROM users),
      'documents', (SELECT count(*) FROM documents),
      'pages', (SELECT count(*) FROM doc_pages),
      'chunks', (SELECT count(*) FROM chunks),
      'conversations', (SELECT count(*) FROM conversations),
      'messages', (SELECT count(*) FROM messages)
    )::text;"
}
counts > "$TMP/counts.json"
log "counts: $(cat "$TMP/counts.json")"

# Per-object hashes let a restore on another host prove it reproduced the
# documents, not merely that a tar extracted without error.
docker run --rm \
  -v "$STORAGE_VOLUME":/data:ro \
  --entrypoint sh "$VOLUME_IMAGE" \
  -c 'cd /data/storage 2>/dev/null && find . -type f -print0 | xargs -0 -r sha256sum || true' \
  > "$TMP/object-hashes.txt"
python3 - "$TMP/object-hashes.txt" "$TMP/objects.json" <<'PY'
import json, sys
src, dst = sys.argv[1:3]
items = []
for line in open(src, encoding="utf-8", errors="replace"):
    line = line.rstrip("\n")
    if not line.strip():
        continue
    digest, _, path = line.partition("  ")
    key = path.lstrip("./")
    if not key or len(digest) != 64:
        continue
    items.append({"key": key, "sha256": digest})
json.dump(items, open(dst, "w"), indent=2)
print(f"{len(items)} object hash(es) recorded")
PY
log "$(python3 -c 'import json,sys;print(len(json.load(open(sys.argv[1]))), "object hashes")' "$TMP/objects.json")"

# --- encryption at rest -------------------------------------------------------
encrypt() {
  openssl enc -aes-256-cbc -salt -pbkdf2 -iter 200000 \
    -pass "file:${BACKUP_KEY_FILE}" -in "$1" -out "$1.enc"
  rm -f "$1"
}
if [ "${BACKUP_NO_ENCRYPT:-0}" != "1" ]; then
  encrypt "$TMP/db.dump"
  encrypt "$TMP/storage.tgz"
  log "encrypted with aes-256-cbc (pbkdf2, 200k iterations)"
else
  log "WARNING: encryption disabled (BACKUP_NO_ENCRYPT=1)"
fi

# --- manifest ----------------------------------------------------------------
sha() {
  if command -v sha256sum >/dev/null; then sha256sum "$1" | cut -d' ' -f1
  else shasum -a 256 "$1" | cut -d' ' -f1; fi
}
{
  echo "{"
  echo "  \"stamp\": \"$STAMP\","
  echo "  \"generated_at\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\","
  echo "  \"encrypted\": $([ "${BACKUP_NO_ENCRYPT:-0}" = "1" ] && echo false || echo true),"
  echo "  \"counts\": $(cat "$TMP/counts.json"),"
  echo "  \"objects\": $(cat "$TMP/objects.json"),"
  echo "  \"artifacts\": ["
  first=1
  for f in "$TMP"/*; do
    [ -f "$f" ] || continue
    base="$(basename "$f")"
    case "$base" in counts.json|manifest.json) continue ;; esac
    [ $first -eq 1 ] || echo ","
    first=0
    printf '    {"name": "%s", "bytes": %s, "sha256": "%s"}' "$base" "$(wc -c < "$f" | tr -d ' ')" "$(sha "$f")"
  done
  echo ""
  echo "  ]"
  echo "}"
} > "$TMP/manifest.json"

mv "$TMP" "$OUT"
chmod 700 "$OUT"
log "wrote $OUT"

# --- off-host copy -----------------------------------------------------------
OFFSITE="none"
# S3-compatible transport (boto3, already a backend dependency). This is the
# supported off-host path when rclone is not installed; R2/B2/MinIO/Storj all
# speak it. Credentials are read from BACKUP_S3_* env vars only.
if [ -n "${BACKUP_S3_URI:-}" ]; then
  PY="python3"
  python3 -c 'import boto3' 2>/dev/null || PY="uv run python"
  if OUTS3="$(PYTHONPATH=backend $PY scripts/backup_s3.py upload "$OUT" --uri "$BACKUP_S3_URI" --keep "$KEEP" 2>&1)"; then
    printf '%s\n' "$OUTS3" | sed 's/^/  /'
    OFFSITE="$(printf '%s\n' "$OUTS3" | sed -n 's/^OFFSITE_URI=//p')"
    log "off-host copy uploaded: $OFFSITE"
  else
    printf '%s\n' "$OUTS3" | sed 's/^/  /' >&2
    fail "off-host S3 copy failed"
    [ "${BACKUP_REQUIRE_OFFSITE:-0}" = "1" ] && { write_status 0 "offsite S3 copy failed"; exit 3; }
  fi
fi
if [ "$OFFSITE" = "none" ] && [ -n "${BACKUP_REMOTE:-}" ]; then
  if command -v rclone >/dev/null; then
    if rclone copy "$OUT" "$BACKUP_REMOTE/$(basename "$OUT")" --checksum --immutable; then
      if rclone check "$OUT" "$BACKUP_REMOTE/$(basename "$OUT")" --one-way >/dev/null; then
        OFFSITE="rclone:$BACKUP_REMOTE"
        log "off-host copy verified"
      else
        fail "off-host copy exists but verification failed"
        [ "${BACKUP_REQUIRE_OFFSITE:-0}" = "1" ] && { write_status 0 "offsite verification failed"; exit 3; }
      fi
    else
      fail "off-host copy failed"
      [ "${BACKUP_REQUIRE_OFFSITE:-0}" = "1" ] && { write_status 0 "offsite copy failed"; exit 3; }
    fi
  else
    fail "BACKUP_REMOTE is set but rclone is not installed"
    [ "${BACKUP_REQUIRE_OFFSITE:-0}" = "1" ] && { write_status 0 "rclone missing"; exit 3; }
  fi
elif [ "$OFFSITE" = "none" ]; then
  [ "${BACKUP_REQUIRE_OFFSITE:-0}" = "1" ] && { fail "BACKUP_REQUIRE_OFFSITE=1 but BACKUP_S3_URI/BACKUP_REMOTE is unset"; write_status 0 "no offsite destination"; exit 3; }
  log "WARNING: no off-host destination configured; this copy is on the same host"
fi

# A copy that cannot be read back is not a backup. Verify the remote artefacts
# against the local manifest on every run (cheap at this size, and it turns a
# silent corruption into a failed run).
if [ "$OFFSITE" != "none" ] && [ "${OFFSITE#s3://}" != "$OFFSITE" ]; then
  PY="python3"
  python3 -c 'import boto3' 2>/dev/null || PY="uv run python"
  if ! PYTHONPATH=backend $PY scripts/backup_s3.py verify "$OUT" --uri "$BACKUP_S3_URI" >/tmp/recto-offsite-verify.log 2>&1; then
    sed 's/^/  /' /tmp/recto-offsite-verify.log >&2
    fail "off-host verification failed (remote copy unreadable or corrupt)"
    OFFSITE="$OFFSITE (unverified)"
    [ "${BACKUP_REQUIRE_OFFSITE:-0}" = "1" ] && { write_status 0 "offsite verify failed"; exit 3; }
  else
    log "off-host verification passed (download + sha256)"
  fi
fi

# --- retention ---------------------------------------------------------------
# Portable to bash 3.2 on macOS: no mapfile, no array slicing.
count=0
while IFS= read -r old; do
  count=$((count + 1))
  if [ "$count" -gt "$KEEP" ]; then
    rm -rf "$old"
    log "retention: removed $(basename "$old")"
  fi
done <<EOF
$(ls -1d "$BACKUP_DIR"/recto-* 2>/dev/null | sort -r || true)
EOF

python3 - "$BACKUP_DIR" "$STAMP" "$OFFSITE" <<'PY'
import json, sys, time
out, stamp, offsite = sys.argv[1:4]
with open(f"{out}/last-success.json", "w") as fh:
    json.dump({
        "ok": True,
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stamp": stamp,
        "offsite": offsite,
    }, fh, indent=2)
PY
log "backup complete: $STAMP (offsite: $OFFSITE)"
