"""Centralized tenant visibility & document access helpers (R-15).

Every document lookup and raw retrieval SQL query imports its visibility rule
from here so adding a new route or query cannot accidentally omit the
`(owner OR is_demo)` check.
"""

from __future__ import annotations

from collections.abc import Sequence

from app.models import Document
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import ColumnElement

CHUNK_VISIBILITY_SQL = "(c.user_id = :uid OR d.is_demo)"


def document_visibility_filter(
    user_id: str,
    *,
    allow_demo: bool = True,
) -> ColumnElement[bool]:
    """SQLAlchemy filter matching documents readable by `user_id`."""
    if allow_demo:
        return (Document.user_id == user_id) | (Document.is_demo.is_(True))
    return Document.user_id == user_id


async def get_visible_document(
    db: AsyncSession,
    document_id: str,
    user_id: str,
    *,
    allow_demo: bool = True,
) -> Document:
    """Return `document_id` if visible to `user_id`, else raise 404."""
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            document_visibility_filter(user_id, allow_demo=allow_demo),
        )
    )
    doc = result.scalar_one_or_none()
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


async def get_visible_documents(
    db: AsyncSession,
    document_ids: Sequence[str],
    user_id: str,
    *,
    allow_demo: bool = True,
) -> list[Document]:
    """Validate every document ID atomically; raise 404 wholesale if any is invisible."""
    unique_ids = list(dict.fromkeys(document_ids))
    if not unique_ids:
        return []
    rows = (
        await db.execute(
            select(Document).where(
                Document.id.in_(unique_ids),
                document_visibility_filter(user_id, allow_demo=allow_demo),
            )
        )
    ).scalars().all()
    by_id = {doc.id: doc for doc in rows}
    if len(by_id) != len(unique_ids):
        raise HTTPException(status_code=404, detail="Document not found")
    return [by_id[did] for did in unique_ids]
