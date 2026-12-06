from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from app.config import settings
from app.models import StorageGC
from app.services.storage import Storage
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

# Deletions are retried with a short backoff; a missing object is success, so the
# only failures are transient storage errors or permissions.
_MAX_BACKOFF_SECONDS = 3600


@dataclass
class DrainResult:
    deleted: int = 0
    failed: int = 0
    remaining: int = 0


async def queue_delete(
    db: AsyncSession,
    storage_key: str,
    reason: str,
    *,
    delay_seconds: int = 0,
    now: datetime | None = None,
) -> None:
    """Record that ``storage_key`` must be deleted, without committing.

    The caller commits this together with the row change it belongs to. When a
    key is already queued, the earlier deadline wins so a pending upload intent
    cannot postpone a real document deletion.
    """
    moment = now or datetime.now(UTC)
    due = moment + timedelta(seconds=max(delay_seconds, 0))
    stmt = pg_insert(StorageGC).values(
        storage_key=storage_key, reason=reason, not_before=due, created_at=moment
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=[StorageGC.storage_key],
        set_={"not_before": func.least(StorageGC.not_before, stmt.excluded.not_before)},
    )
    await db.execute(stmt)


async def claim_object(db: AsyncSession, storage_key: str) -> None:
    """Mark an upload intent as fulfilled: the object is now referenced by a row.

    Deleting the intent in the same transaction as the row insert is what makes
    the pair atomic from the drainer's point of view.
    """
    from sqlalchemy import delete

    await db.execute(delete(StorageGC).where(StorageGC.storage_key == storage_key))


async def drain(
    db: AsyncSession,
    storage: Storage,
    *,
    limit: int | None = None,
    now: datetime | None = None,
) -> DrainResult:
    """Delete due objects in a bounded batch. Safe to run concurrently.

    Object deletion is attempted first and the row is only removed afterwards,
    so a crash between the two leaves the intent for the next run. Deleting an
    already absent object is treated as success by every backend.
    """
    moment = now or datetime.now(UTC)
    batch = limit or settings.storage_gc_batch_size
    rows = (
        await db.execute(
            select(StorageGC)
            .where(StorageGC.not_before <= moment)
            .order_by(StorageGC.not_before)
            .limit(batch)
            .with_for_update(skip_locked=True)
        )
    ).scalars().all()
    result = DrainResult()
    for row in rows:
        try:
            await storage.delete(row.storage_key)
        except Exception as exc:
            row.attempts += 1
            row.last_error = str(exc)[:500]
            backoff = min(_MAX_BACKOFF_SECONDS, 30 * 2 ** min(row.attempts, 7))
            row.not_before = moment + timedelta(seconds=backoff)
            result.failed += 1
            logger.warning(
                "storage_gc_delete_failed key=%s attempts=%d error=%s",
                row.storage_key,
                row.attempts,
                type(exc).__name__,
            )
        else:
            await db.delete(row)
            result.deleted += 1
    await db.commit()
    result.remaining = (
        await db.scalar(select(func.count()).select_from(StorageGC))
    ) or 0
    return result


async def drain_keys(
    db: AsyncSession, storage: Storage, keys: list[str]
) -> DrainResult:
    """Best-effort immediate deletion of specific intents (used after a commit)."""
    result = DrainResult()
    for key in dict.fromkeys(keys):
        row = (
            await db.execute(select(StorageGC).where(StorageGC.storage_key == key))
        ).scalar_one_or_none()
        if row is None:
            continue
        try:
            await storage.delete(key)
        except Exception as exc:
            row.attempts += 1
            row.last_error = str(exc)[:500]
            row.not_before = datetime.now(UTC) + timedelta(
                seconds=min(_MAX_BACKOFF_SECONDS, 30 * 2 ** min(row.attempts, 7))
            )
            result.failed += 1
            logger.warning(
                "storage_gc_immediate_delete_failed key=%s error=%s", key, type(exc).__name__
            )
        else:
            await db.delete(row)
            result.deleted += 1
    await db.commit()
    result.remaining = (await db.scalar(select(func.count()).select_from(StorageGC))) or 0
    return result
