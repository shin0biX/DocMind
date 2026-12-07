"""Cached operational gauges for `/metrics`.

The scrape path must stay cheap and must never be able to hang a request: the
database aggregates and the Redis calls are collected at most once every
`METRICS_CACHE_SECONDS`, under a hard deadline, and a failed collection yields
no gauges rather than an error. A failure is counted once per collection
attempt, not once per scrape, so a broken dependency cannot multiply the work.

No lock is taken. Two scrapes arriving at the same instant may both collect;
that is bounded, harmless and preferable to serialising scrapes behind a lock
held by a slow query. Per-process by design: with several replicas, scrape each.
"""

from __future__ import annotations

import asyncio
import time

from app.config import settings
from app.db import SessionLocal
from app.services import metrics
from app.services.ratelimit import shared_redis
from sqlalchemy import text

_cached_at: float = 0.0
_cached_lines: list[str] = []
WORKER_HEARTBEAT_KEY = "worker:heartbeat"


async def _collect() -> list[str]:
    lines: list[str] = []

    async with SessionLocal() as db:
        rows = (
            await db.execute(text("SELECT status, count(*) FROM documents GROUP BY status"))
        ).all()
        for status_name, count in rows:
            lines.append(f'recto_documents_by_status{{status="{status_name}"}} {int(count)}')
        pending = await db.scalar(text("SELECT count(*) FROM storage_gc"))
        lines.append(f"recto_storage_gc_pending {int(pending or 0)}")
        stale = await db.scalar(
            text(
                "SELECT count(*) FROM documents WHERE processing_token IS NOT NULL "
                "AND processing_started_at < now() - (:stale * interval '1 second')"
            ),
            {"stale": settings.document_processing_stale_seconds},
        )
        lines.append(f"recto_documents_stale_processing {int(stale or 0)}")

    client = shared_redis()
    if client is not None:
        try:
            depth = await client.zcard("arq:queue")
            lines.append(f"recto_ingest_queue_depth {int(depth)}")
        except Exception:
            pass
        try:
            raw = await client.get(WORKER_HEARTBEAT_KEY)
        except Exception:
            raw = None
        if raw is None:
            state, age = "stale", None
        else:
            try:
                age = max(0.0, time.time() - float(raw))
                state = "ok" if age <= settings.worker_heartbeat_ttl_seconds else "stale"
            except (TypeError, ValueError):
                state, age = "stale", None
        lines.append(f'recto_worker_heartbeat{{state="{state}"}} {1 if state == "ok" else 0}')
        if age is not None:
            lines.append(f"recto_worker_heartbeat_age_seconds {age:g}")
    return lines


async def operational_lines() -> list[str]:
    global _cached_at, _cached_lines
    now = time.monotonic()
    if _cached_lines and now - _cached_at < max(settings.metrics_cache_seconds, 1):
        return _cached_lines
    try:
        lines = await asyncio.wait_for(
            _collect(), timeout=max(settings.metrics_collection_timeout_seconds, 0.1)
        )
    except Exception:
        metrics.inc("recto_metrics_collection_errors_total")
        lines = []
    _cached_at = time.monotonic()
    _cached_lines = lines
    return lines


def reset() -> None:
    """Test helper: forget the cached snapshot."""
    global _cached_at, _cached_lines
    _cached_at = 0.0
    _cached_lines = []
