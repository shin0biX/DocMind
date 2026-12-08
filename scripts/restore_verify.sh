#!/usr/bin/env bash
# Cross-host-style restore verification.
#
# Restores a backup into a *fresh, isolated* Postgres + Redis + API on their own
# Docker network and their own storage directory, so nothing from the live stack
# is reachable. Because this runs on the same physical machine it is not proof
# against host loss; it is proof that the artefacts alone are sufficient to
# bring Recto back (the same steps run on another host).
#
#   scripts/restore_verify.sh                     # latest local backup
#   STAMP=recto-20261207-105119 BACKUP_S3_URI=s3://bucket/prefix \
#     scripts/restore_verify.sh                   # pull from off-host storage
#
# Writes $BACKUP_DIR/restore-verify.json (read by scripts/monitor_alerts.py) and
# exits non-zero when any check fails. Removes only the containers, network and
# volume it created.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077

BACKUP_DIR="${BACKUP_DIR:-$HOME/.recto-backups}"
WORK="${RESTORE_WORK:-$HOME/.recto-m11-restore}"
API_PORT="${RESTORE_API_PORT:-58011}"
PG_IMAGE="${PG_IMAGE:-pgvector/pgvector:pg16}"
NET="recto-restore-net"
PG="recto-restore-pg"
REDIS="recto-restore-redis"
API="recto-restore-api"
WORKER="recto-restore-worker"
KEY="${BACKUP_KEY_FILE:?BACKUP_KEY_FILE is required}"

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
die() {
  log "RESTORE VERIFY FAILED: $*" >&2
  python3 - "$BACKUP_DIR" "$*" <<'PY' || true
import json, sys, time
out, error = sys.argv[1:3]
json.dump({"ok": False, "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "error": error},
          open(f"{out}/restore-verify.json", "w"), indent=2)
PY
  cleanup
  exit 1
}

cleanup() {
  docker rm -f "$API" "$WORKER" "$REDIS" "$PG" >/dev/null 2>&1 || true
  docker network rm "$NET" >/dev/null 2>&1 || true
  docker volume rm "$PG-vol" >/dev/null 2>&1 || true
}
trap cleanup EXIT

mkdir -p "$BACKUP_DIR" "$WORK"
rm -rf "$WORK/backup" "$WORK/storage"
STARTED=$(date +%s)

# --- select and fetch the backup --------------------------------------------
if [ -n "${STAMP:-}" ]; then
  mkdir -p "$WORK/backup"
  if [ -z "${BACKUP_S3_URI:-}" ]; then
    die "STAMP is set but BACKUP_S3_URI is missing"
  fi
  log "downloading $STAMP from off-host storage"
  PY="python3"; python3 -c 'import boto3' 2>/dev/null || PY="uv run python"
  BACKUP_PULL_DIR="$WORK/backup" PYTHONPATH=backend $PY scripts/backup_s3.py \
    download "$STAMP" --uri "$BACKUP_S3_URI" || die "remote download failed"
  BACKUP="$WORK/backup"
else
  BACKUP="$(ls -1d "$BACKUP_DIR"/recto-* 2>/dev/null | sort | tail -1 || true)"
  [ -n "$BACKUP" ] || die "no local backup found in $BACKUP_DIR"
fi
log "using backup $(basename "$BACKUP")"
DOWNLOAD_SECONDS=$(( $(date +%s) - STARTED ))

# --- verify artefacts --------------------------------------------------------
log "verifying manifest checksums"
python3 - "$BACKUP" <<'PY' || die "checksum verification failed"
import hashlib, json, sys, os
root = sys.argv[1]
manifest = json.load(open(os.path.join(root, "manifest.json")))
for art in manifest["artifacts"]:
    path = os.path.join(root, art["name"])
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != art["sha256"]:
        raise SystemExit(f"checksum mismatch for {art['name']}")
print(f"verified {len(manifest['artifacts'])} artefact(s)")
PY

ENCRYPTED="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["encrypted"])' "$BACKUP/manifest.json")"
decrypt() {
  if [ "$ENCRYPTED" = "True" ]; then
    openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass "file:${KEY}" -in "$1" -out "$2"
  else
    cp "$1" "$2"
  fi
}
DUMP="$BACKUP/db.dump"; [ -f "$DUMP.enc" ] && DUMP="$DUMP.enc"
TAR="$BACKUP/storage.tgz"; [ -f "$TAR.enc" ] && TAR="$TAR.enc"
decrypt "$DUMP" "$WORK/db.dump"
decrypt "$TAR" "$WORK/storage.tgz"
mkdir -p "$WORK/storage"
tar -xzf "$WORK/storage.tgz" -C "$WORK/storage"
log "objects extracted: $(find "$WORK/storage" -type f | wc -l | tr -d ' ')"

# --- isolated runtime --------------------------------------------------------
cleanup
docker network create "$NET" >/dev/null
docker run -d --name "$PG" --network "$NET" -e POSTGRES_USER=recto -e POSTGRES_PASSWORD=recto \
  -e POSTGRES_DB=recto -v "$PG-vol:/var/lib/postgresql/data" "$PG_IMAGE" >/dev/null
docker run -d --name "$REDIS" --network "$NET" redis:7-alpine >/dev/null
for _ in $(seq 1 40); do
  docker exec "$PG" pg_isready -U recto >/dev/null 2>&1 && break; sleep 1
done
docker exec "$PG" pg_isready -U recto >/dev/null || die "isolated Postgres never became ready"

log "restoring dump into the isolated database"
docker exec -i "$PG" pg_restore -U recto -d recto --no-owner --no-privileges < "$WORK/db.dump"
RESTORE_SECONDS=$(( $(date +%s) - STARTED ))

docker run -d --name "$API" --network "$NET" --env-file .env \
  -e DATABASE_URL="postgresql+asyncpg://recto:recto@$PG:5432/recto" \
  -e REDIS_URL="redis://$REDIS:6379/0" \
  -e STORAGE_BACKEND=local -e STORAGE_LOCAL_PATH=/restored/storage \
  -e ENVIRONMENT=development -e COOKIE_SECURE=false \
  -p "127.0.0.1:$API_PORT:8000" \
  -v "$WORK/storage:/restored/storage" \
  docmind-api >/dev/null
# A worker is part of the deployment, not an optional extra: without it
# readiness is degraded and post-restore ingestion cannot be proven.
docker run -d --name "$WORKER" --network "$NET" --env-file .env \
  -e DATABASE_URL="postgresql+asyncpg://recto:recto@$PG:5432/recto" \
  -e REDIS_URL="redis://$REDIS:6379/0" \
  -e STORAGE_BACKEND=local -e STORAGE_LOCAL_PATH=/restored/storage \
  -e ENVIRONMENT=development -e COOKIE_SECURE=false \
  -v "$WORK/storage:/restored/storage" \
  docmind-worker arq app.worker.WorkerSettings >/dev/null
for _ in $(seq 1 60); do
  status=$(curl -sf -m 2 "http://127.0.0.1:$API_PORT/readyz" 2>/dev/null | python3 -c 'import json,sys;print(json.load(sys.stdin).get("status"))' 2>/dev/null || true)
  [ "$status" = "ready" ] && break
  sleep 2
done
READY_SECONDS=$(( $(date +%s) - STARTED ))

# --- behavioural checks ------------------------------------------------------
USER_ID="$(docker exec "$PG" psql -U recto -d recto -tAc "SELECT user_id FROM documents GROUP BY user_id ORDER BY count(*) DESC, user_id LIMIT 1" | tr -d ' ')"
[ -n "$USER_ID" ] || die "restored database has no users"
TOKEN="$(PYTHONPATH=backend uv run python -c "from app.security import create_access_token; print(create_access_token('$USER_ID'))" | tail -1)"

set +e
BEFORE_READY=$SECONDS
BACKUP="$BACKUP" WORK="$WORK" TOKEN="$TOKEN" PG="$PG" API_PORT="$API_PORT" RESTORED_USER_ID="$USER_ID" \
BACKUP_DIR_FOR_STATUS="$BACKUP_DIR" \
DOWNLOAD_SECONDS="$DOWNLOAD_SECONDS" RESTORE_SECONDS="$RESTORE_SECONDS" READY_SECONDS="$READY_SECONDS" \
START_EPOCH="$STARTED" PYTHONPATH=backend uv run python - <<'PY'
import hashlib, json, os, subprocess, time
from pathlib import Path

import httpx

backup = Path(os.environ["BACKUP"])
work = Path(os.environ["WORK"])
started = int(os.environ["START_EPOCH"])
client = httpx.Client(
    base_url=f"http://127.0.0.1:{os.environ['API_PORT']}",
    headers={"Authorization": f"Bearer {os.environ['TOKEN']}"},
    timeout=180,
)
manifest = json.loads((backup / "manifest.json").read_text())
failures: list[str] = []
timings: dict[str, float] = {}

def step(name: str):
    class _Timer:
        def __enter__(self):
            self.t = time.monotonic()
        def __exit__(self, *_):
            timings[name] = round(time.monotonic() - self.t, 2)
    return _Timer()

def psql(sql: str) -> str:
    return subprocess.run(
        ["docker", "exec", os.environ["PG"], "psql", "-U", "recto", "-d", "recto", "-tAc", sql],
        capture_output=True, text=True, check=True,
    ).stdout.strip()

with step("checks"):
    ready = client.get("/readyz")
    if ready.status_code != 200 or ready.json().get("status") != "ready":
        failures.append(f"readiness: {ready.status_code} {ready.text[:120]}")

    counts = json.loads(psql(
        "SELECT json_build_object('users',(SELECT count(*) FROM users),"
        "'documents',(SELECT count(*) FROM documents),"
        "'pages',(SELECT count(*) FROM doc_pages),"
        "'chunks',(SELECT count(*) FROM chunks),"
        "'conversations',(SELECT count(*) FROM conversations),"
        "'messages',(SELECT count(*) FROM messages))::text"
    ))
    if counts != manifest["counts"]:
        failures.append(f"row counts differ: {counts} != {manifest['counts']}")

    null_embeddings = int(psql("SELECT count(*) FROM chunks WHERE embedding IS NULL"))
    if null_embeddings:
        failures.append(f"{null_embeddings} chunk(s) without embeddings")

    # Every object the backup recorded must be present and byte-identical.
    missing, corrupt = [], []
    for item in manifest.get("objects", []):
        path = work / "storage" / item["key"]
        if not path.is_file():
            missing.append(item["key"])
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            corrupt.append(item["key"])
    if missing:
        failures.append(f"{len(missing)} object(s) missing, e.g. {missing[0]}")
    if corrupt:
        failures.append(f"{len(corrupt)} object(s) corrupt, e.g. {corrupt[0]}")

    docs = client.get("/api/v1/documents").json()
    owned = int(psql(f"SELECT count(*) FROM documents WHERE user_id = '{os.environ.get('RESTORED_USER_ID', '')}'"))
    if len(docs) != owned:
        failures.append(f"API listed {len(docs)} documents but the account owns {owned}")

    if not isinstance(docs, list):
        failures.append(f"document list was not a list: {docs}")
        docs = []

    # File download must be the real bytes, not just a 200. Every object's
    # integrity is already checked against the manifest above, so the API sample
    # stays bounded on large datasets.
    hashes = {o["key"]: o["sha256"] for o in manifest.get("objects", [])}
    keys = dict(
        line.split("|", 1)
        for line in psql("SELECT id::text || '|' || storage_key FROM documents").splitlines()
        if "|" in line
    )
    downloadable = 0
    for doc in [d for d in docs if d.get("storage_key", "") or True][:25]:
        expected = hashes.get(keys.get(doc["id"], ""))
        blob = client.get(f"/api/v1/documents/{doc['id']}/file")
        if blob.status_code != 200:
            failures.append(f"download failed for {doc['name']}: {blob.status_code}")
            continue
        if expected and hashlib.sha256(blob.content).hexdigest() != expected:
            failures.append(f"download content mismatch for {doc['name']}")
            continue
        downloadable += 1

    # Real answer over restored data, with citations that resolve to real chunks.
    answerable = [
        d for d in docs if d["chunk_count"] and d["status"] == "ready"
    ] if os.environ.get("RESTORE_SKIP_CHAT") != "1" else []
    if answerable:
        doc = max(answerable, key=lambda d: d.get("page_count") or 0)
        with step("chat"):
            raw = client.post(
                "/api/v1/chat",
                json={"document_ids": [doc["id"]], "question": "Summarise the key points of this document."},
            ).text
        events: dict[str, list] = {}
        for block in raw.split("\n\n"):
            name = data = None
            for line in block.splitlines():
                if line.startswith("event:"):
                    name = line[6:].strip()
                elif line.startswith("data:"):
                    data = line[5:].strip()
            if name and data:
                try:
                    events.setdefault(name, []).append(json.loads(data))
                except Exception:
                    pass
        if "done" not in events:
            failures.append("chat did not complete (no done event)")
        citations = []
        for payload in events.get("citations", []):
            citations.extend(payload.get("citations", []) if isinstance(payload, dict) else [])
        if not citations:
            failures.append("answer carried no citations")
        resolved = 0
        for citation in citations:
            chunk_id = citation.get("chunk_id")
            if chunk_id and psql(f"SELECT count(*) FROM chunks WHERE id = '{chunk_id}'") == "1":
                resolved += 1
        if citations and resolved != len(citations):
            failures.append(f"{len(citations) - resolved}/{len(citations)} citations unresolved")
        # Ingestion after a restore: storage is writable, the worker functions,
        # and the lease path works on restored data.
        with step("ingest"):
            upload = client.post(
                "/api/v1/documents",
                files=[("files", ("restore-smoke.txt", b"Restore smoke check. " * 40, "text/plain"))],
            )
            new_id = upload.json()[0]["id"] if upload.status_code == 200 else None
            if new_id is None:
                failures.append(f"post-restore upload failed: {upload.status_code}")
            else:
                deadline = time.time() + 90
                status_value = "uploaded"
                while time.time() < deadline:
                    listing = {d["id"]: d for d in client.get("/api/v1/documents").json()}
                    status_value = listing.get(new_id, {}).get("status", "missing")
                    if status_value in {"ready", "failed"}:
                        break
                    time.sleep(1)
                if status_value != "ready":
                    failures.append(f"post-restore ingest ended as {status_value}")

        conversation = (events.get("conversation") or [{}])[0]
        cid = conversation.get("id") if isinstance(conversation, dict) else None
        if cid:
            messages = client.get(f"/api/v1/conversations/{cid}/messages").json()
            if len(messages) < 2 or not messages[-1].get("citations"):
                failures.append("persisted conversation lacks the answer or its citations")
            export = client.get(f"/api/v1/conversations/{cid}/export?format=md")
            if export.status_code != 200 or not export.text.strip():
                failures.append("conversation export failed")

record = {
    "ok": not failures,
    "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "backup": backup.name,
    "download_seconds": int(os.environ["DOWNLOAD_SECONDS"]),
    "restore_seconds": int(os.environ["RESTORE_SECONDS"]),
    "ready_seconds": int(os.environ["READY_SECONDS"]),
    "total_seconds": int(time.time()) - started,
    "counts": manifest["counts"],
    "objects": len(manifest.get("objects", [])),
    "timings": timings,
    "failures": failures,
    "error": "; ".join(failures) if failures else None,
}
(backup.parent if backup.name.startswith("recto-") is False else backup.parent)
Path(os.environ.get("BACKUP_DIR_FOR_STATUS") or backup.parent, "restore-verify.json").write_text(
    json.dumps(record, indent=2)
)
print(json.dumps(record, indent=2))
raise SystemExit(0 if not failures else 1)
PY
CHECK_STATUS=$?
set -e
if [ "$CHECK_STATUS" -ne 0 ]; then
  # The python step already wrote restore-verify.json with the real failures;
  # do not overwrite that detail with a generic message.
  log "RESTORE VERIFY FAILED: behavioural checks (see restore-verify.json)" >&2
  cleanup
  exit 1
fi

TOTAL_SECONDS=$(( $(date +%s) - STARTED ))
log "restore verification passed in ${TOTAL_SECONDS}s (download/restore/ready recorded in restore-verify.json)"
