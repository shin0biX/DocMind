"""Account lifecycle: take your data out, or delete the account entirely.

Deleting is the one destructive action in the product, so it removes everything the account
owns in one transaction and then the stored files: rows first (so a half-finished file delete
cannot leave rows pointing at missing files), files second, best effort, because a missing
object is not a reason to keep the account alive.
"""

from __future__ import annotations

import logging
from contextlib import suppress
from datetime import UTC, datetime
from typing import Any

from app.db import get_db
from app.deps import get_current_user
from app.models import (
    ApiKey,
    Collection,
    Conversation,
    Document,
    Extraction,
    Message,
    QuestionBank,
    Summary,
    UsageLedger,
    User,
    UserModelSettings,
)
from app.services import storage_gc
from app.services.storage import get_storage
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["account"])


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


@router.get("/me/export")
async def export_account(
    user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Everything this account holds, as one JSON file. No file bytes, only the metadata."""
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Account not found")

    documents = (
        await db.execute(select(Document).where(Document.user_id == user_id).order_by(Document.created_at))
    ).scalars().all()
    doc_names = {doc.id: doc.name for doc in documents}
    conversations = (
        await db.execute(
            select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.created_at)
        )
    ).scalars().all()
    messages: dict[str, list[dict[str, Any]]] = {}
    if conversations:
        rows = (
            await db.execute(
                select(Message)
                .where(Message.conversation_id.in_([c.id for c in conversations]))
                .order_by(Message.created_at)
            )
        ).scalars().all()
        for message in rows:
            messages.setdefault(message.conversation_id, []).append({
                "role": message.role,
                "content": message.content,
                "headline": message.headline,
                "created_at": _iso(message.created_at),
            })
    extractions = (
        await db.execute(select(Extraction).where(Extraction.user_id == user_id))
    ).scalars().all()
    summaries = (
        await db.execute(
            select(Summary).where(Summary.document_id.in_(list(doc_names) or [""]))
        )
    ).scalars().all()
    collections = (
        await db.execute(select(Collection).where(Collection.user_id == user_id))
    ).scalars().all()
    ledger = (
        await db.execute(select(UsageLedger).where(UsageLedger.user_id == user_id))
    ).scalars().all()

    by_kind: dict[str, float] = {}
    tokens = 0
    for row in ledger:
        by_kind[row.kind] = by_kind.get(row.kind, 0.0) + (row.cost_usd or 0.0)
        tokens += (row.prompt_tokens or 0) + (row.completion_tokens or 0)

    payload = {
        "exported_at": datetime.now(UTC).isoformat(),
        "account": {
            "email": user.email,
            "is_guest": user.is_guest,
            "created_at": _iso(user.created_at),
            "email_verified": user.email_verified_at is not None,
        },
        "documents": [
            {
                "name": doc.name,
                "mime_type": doc.mime_type,
                "size_bytes": doc.size_bytes,
                "status": doc.status,
                "page_count": doc.page_count,
                "chunk_count": doc.chunk_count,
                "created_at": _iso(doc.created_at),
            }
            for doc in documents
        ],
        "conversations": [
            {
                "title": conv.title,
                "created_at": _iso(conv.created_at),
                "messages": messages.get(conv.id, []),
            }
            for conv in conversations
        ],
        "extractions": [
            {
                "document": doc_names.get(item.document_id),
                "name": item.name,
                "status": item.status,
                "result": item.result,
                "created_at": _iso(item.created_at),
            }
            for item in extractions
        ],
        "summaries": [
            {
                "document": doc_names.get(item.document_id),
                "model": item.model,
                "result": item.result,
                "created_at": _iso(item.created_at),
            }
            for item in summaries
        ],
        "collections": [
            {"name": item.name, "description": item.description} for item in collections
        ],
        "usage": {"by_kind": by_kind, "tokens": tokens, "total_usd": sum(by_kind.values())},
    }
    return JSONResponse(
        content=payload,
        headers={"Content-Disposition": 'attachment; filename="recto-account-export.json"'},
    )


@router.delete("/me")
async def delete_account(
    response: Response,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Account not found")

    storage_keys = [
        key
        for key in (
            await db.execute(select(Document.storage_key).where(Document.user_id == user_id))
        ).scalars().all()
        if key
    ]

    # Storage intents are written in the same transaction as the row deletions, so
    # a crash after this commit cannot leave a file nobody knows about.
    for key in storage_keys:
        await storage_gc.queue_delete(db, key, "account-delete")
        await storage_gc.queue_delete(db, f"{key}.preview.pdf", "account-delete")

    # Children first: a deferred FK cascade would also do it, but doing it explicitly keeps this
    # correct if a future model forgets ON DELETE CASCADE.
    conversation_ids = (
        await db.execute(select(Conversation.id).where(Conversation.user_id == user_id))
    ).scalars().all()
    if conversation_ids:
        await db.execute(delete(Message).where(Message.conversation_id.in_(conversation_ids)))
    for model in (
        Conversation,
        QuestionBank,
        Extraction,
        Collection,
        ApiKey,
        UserModelSettings,
        UsageLedger,
        Document,
    ):
        await db.execute(delete(model).where(model.user_id == user_id))
    await db.delete(user)
    await db.commit()

    storage = get_storage()
    keys = [k for key in storage_keys for k in (key, f"{key}.preview.pdf")]
    with suppress(Exception):
        await storage_gc.drain_keys(db, storage, keys)

    response.delete_cookie("refresh_token")
    return {"ok": True, "documents_removed": len(storage_keys)}
