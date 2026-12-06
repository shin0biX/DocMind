#!/usr/bin/env python3
"""Reconcile object storage with the database.

Dry-run by default. With ``--apply`` it drains queued deletions, removes
unreferenced objects older than the retention window, and marks documents whose
file is missing as failed.

    PYTHONPATH=backend uv run python scripts/storage_reconcile.py
    PYTHONPATH=backend uv run python scripts/storage_reconcile.py --apply --limit 500

Safety rules, in order:
1. Only objects that no document row references (directly or as its preview) are
   candidates, and only after ``--retention-seconds`` (uploads still in progress
   are newer than that, and also carry a pending intent).
2. Intents in ``storage_gc`` are never treated as orphans; the drainer owns them.
3. A document whose file is missing is marked failed, never deleted, so the user
   can see why and re-upload.
4. Every action count is bounded by ``--limit``; a second run continues.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
from datetime import UTC, datetime

from app.config import settings
from app.db import SessionLocal
from app.models import Document, StorageGC
from app.services import storage_gc
from app.services.storage import get_storage
from sqlalchemy import func, select

logger = logging.getLogger("storage_reconcile")


def _event(**fields: object) -> None:
    logger.info(json.dumps(fields, sort_keys=True, default=str))


async def reconcile(
    *,
    apply: bool,
    limit: int,
    retention_seconds: int,
) -> dict[str, int]:
    counters = {
        "gc_due": 0,
        "gc_deleted": 0,
        "gc_failed": 0,
        "objects_scanned": 0,
        "orphan_objects": 0,
        "deleted_objects": 0,
        "skipped_recent": 0,
        "missing_objects": 0,
        "marked_failed": 0,
        "stale_previews": 0,
        "deferred": 0,
    }
    actions = 0
    async with SessionLocal() as db:
        storage = get_storage()
        now = datetime.now(UTC)

        counters["gc_due"] = (
            await db.scalar(
                select(func.count()).select_from(StorageGC).where(StorageGC.not_before <= now)
            )
        ) or 0
        if apply and counters["gc_due"]:
            result = await storage_gc.drain(db, storage, limit=limit, now=now)
            counters["gc_deleted"] = result.deleted
            counters["gc_failed"] = result.failed
            actions += result.deleted + result.failed

        keys = set(await storage.list())
        counters["objects_scanned"] = len(keys)
        docs = (await db.execute(select(Document))).scalars().all()
        referenced = set()
        for doc in docs:
            referenced.add(doc.storage_key)
            referenced.add(f"{doc.storage_key}.preview.pdf")
        gc_keys = set((await db.execute(select(StorageGC.storage_key))).scalars().all())

        for doc in docs:
            if doc.storage_key in keys:
                continue
            counters["missing_objects"] += 1
            _event(event="missing_object", document_id=doc.id, key=doc.storage_key)
            if apply and doc.status != "failed":
                doc.status = "failed"
                doc.error = (
                    "The original file is missing from storage (storage_missing). "
                    "Upload the document again."
                )
                counters["marked_failed"] += 1
        if apply:
            await db.commit()

        # Previews of documents that failed are regenerable; queue them for the
        # drainer instead of deleting inline so a concurrent reprocess cannot
        # observe a half-deleted state.
        for doc in docs:
            if doc.status != "failed":
                continue
            preview = f"{doc.storage_key}.preview.pdf"
            if preview not in keys:
                continue
            counters["stale_previews"] += 1
            if actions >= limit:
                counters["deferred"] += 1
                continue
            actions += 1
            _event(event="stale_preview", document_id=doc.id, key=preview)
            if apply:
                await storage_gc.queue_delete(db, preview, "stale-preview")
                await db.commit()

        candidates = [
            key for key in keys if key not in referenced and key not in gc_keys
        ]
        for key in sorted(candidates):
            age = await storage.age_seconds(key)
            if age is None:
                continue
            if age < retention_seconds:
                counters["skipped_recent"] += 1
                continue
            counters["orphan_objects"] += 1
            if actions >= limit:
                counters["deferred"] += 1
                continue
            actions += 1
            _event(event="orphan_object", key=key, age_seconds=int(age))
            if apply:
                await storage.delete(key)
                counters["deleted_objects"] += 1

    return counters


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reconcile storage objects with the database")
    parser.add_argument("--apply", action="store_true", help="perform deletions (default: dry run)")
    parser.add_argument("--limit", type=int, default=settings.storage_gc_batch_size)
    parser.add_argument(
        "--retention-seconds",
        type=int,
        default=settings.storage_gc_retention_seconds,
        help="minimum age before an unreferenced object is treated as abandoned",
    )
    parser.add_argument("--json", action="store_true", help="print only the summary JSON")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO if not args.json else logging.WARNING,
        format="%(message)s",
    )
    counters = asyncio.run(
        reconcile(
            apply=args.apply,
            limit=max(1, args.limit),
            retention_seconds=args.retention_seconds,
        )
    )
    summary = {"mode": "apply" if args.apply else "dry-run", **counters}
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
