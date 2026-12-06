#!/usr/bin/env python
"""Find and recover documents stranded by a crashed or lost ingest job.

A processing run holds a lease on the document row. If the worker process dies
(container kill, OOM, host reboot) the lease is never released, and the document
stays in `parsing`/`chunking`/`embedding` forever. A job can also be lost between
the upload commit and the enqueue, leaving `uploaded` with no run at all.

This script identifies both and, with `--apply`, clears the lease and re-enqueues
the ingest job. It is a dry run by default: recovery that silently rewrites rows
is exactly the kind of operation that should need a second flag.

    python scripts/recover_stale_jobs.py
    python scripts/recover_stale_jobs.py --apply
    python scripts/recover_stale_jobs.py --stale-seconds 300 --limit 50
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import UTC, datetime

from app.config import settings
from app.db import SessionLocal
from app.worker import WorkerSettings
from arq import create_pool
from sqlalchemy import text

PROCESSING_STATES = ("parsing", "ocr", "chunking", "embedding")


async def find_stale(stale_seconds: int, limit: int) -> list[dict]:
    async with SessionLocal() as db:
        rows = (
            await db.execute(
                text(
                    "SELECT id, user_id, name, status, processing_token, "
                    "       extract(epoch FROM (now() - processing_started_at))::bigint "
                    "         AS lease_age_seconds, "
                    "       extract(epoch FROM (now() - updated_at))::bigint "
                    "         AS idle_seconds "
                    "FROM documents "
                    "WHERE (processing_token IS NOT NULL "
                    "       AND processing_started_at < now() - (:stale * interval '1 second')) "
                    "   OR (processing_token IS NULL "
                    "       AND status = ANY(:states) "
                    "       AND updated_at < now() - (:stale * interval '1 second')) "
                    "ORDER BY updated_at ASC LIMIT :limit"
                ),
                {"stale": stale_seconds, "states": list(PROCESSING_STATES), "limit": limit},
            )
        ).mappings().all()
        return [dict(row) for row in rows]


async def recover(rows: list[dict], stale_seconds: int) -> int:
    pool = await create_pool(WorkerSettings.redis_settings)
    recovered = 0
    try:
        for row in rows:
            async with SessionLocal() as db:
                # Clearing the stale lease and resetting status in one statement:
                # if another operator recovered the document first, the guard
                # fails and this row is skipped instead of being re-enqueued.
                result = await db.execute(
                    text(
                        "UPDATE documents SET processing_token = NULL, "
                        "processing_started_at = NULL, status = 'uploaded', "
                        "updated_at = now() "
                        "WHERE id = :id AND ("
                        "  (processing_token IS NOT NULL "
                        "   AND processing_started_at < now() - (:stale * interval '1 second')) "
                        "  OR (processing_token IS NULL AND status = ANY(:states) "
                        "      AND updated_at < now() - (:stale * interval '1 second'))"
                        ")"
                    ),
                    {
                        "id": row["id"],
                        "stale": stale_seconds,
                        "states": list(PROCESSING_STATES),
                    },
                )
                await db.commit()
                if result.rowcount == 0:
                    continue
            await pool.enqueue_job("process_document", row["id"])
            recovered += 1
    finally:
        aclose = getattr(pool, "aclose", None)
        if aclose is not None:
            await aclose()
    return recovered


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stale-seconds",
        type=int,
        default=settings.document_processing_stale_seconds,
        help="Age after which a lease or processing state counts as abandoned",
    )
    parser.add_argument("--limit", type=int, default=200)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Clear leases and re-enqueue (without this flag nothing is changed)",
    )
    args = parser.parse_args()

    rows = await find_stale(args.stale_seconds, args.limit)
    summary = {
        "mode": "apply" if args.apply else "dry-run",
        "stale_seconds": args.stale_seconds,
        "found": len(rows),
        "recovered": 0,
        "generated_at": datetime.now(UTC).isoformat(),
        "documents": [
            {
                "id": row["id"],
                "name": row["name"],
                "status": row["status"],
                "lease_held": row["processing_token"] is not None,
                "lease_age_seconds": (
                    int(row["lease_age_seconds"]) if row["lease_age_seconds"] is not None else None
                ),
                "idle_seconds": int(row["idle_seconds"]) if row["idle_seconds"] is not None else None,
            }
            for row in rows
        ],
    }
    if args.apply and rows:
        summary["recovered"] = await recover(rows, args.stale_seconds)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
