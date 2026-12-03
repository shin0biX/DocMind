from __future__ import annotations

import uuid

from app.db import get_db
from app.deps import get_current_user
from app.models import Conversation, ConversationDocument, Document, Message
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/conversations", tags=["conversations"])


class ConversationIn(BaseModel):
    title: str = "New conversation"
    document_ids: list[str] = []


@router.get("")
async def list_conversations(user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Conversation).where(Conversation.user_id == user_id).order_by(desc(Conversation.created_at))
    )
    return [{"id": c.id, "title": c.title, "created_at": c.created_at.isoformat()} for c in result.scalars().all()]


@router.post("")
async def create_conversation(body: ConversationIn, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    unique_ids = list(dict.fromkeys(body.document_ids))
    if unique_ids:
        rows = (
            await db.execute(
                select(Document).where(
                    Document.id.in_(unique_ids),
                    (Document.user_id == user_id) | (Document.is_demo.is_(True)),
                )
            )
        ).scalars().all()
        if len(rows) != len(unique_ids):
            raise HTTPException(status_code=404, detail="Document not found")
    conv = Conversation(id=str(uuid.uuid4()), user_id=user_id, title=body.title)
    db.add(conv)
    for did in unique_ids:
        db.add(ConversationDocument(conversation_id=conv.id, document_id=did))
    await db.commit()
    return {"id": conv.id, "title": conv.title}


@router.get("/{conversation_id}/messages")
async def messages(conversation_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    conv = await db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    result = await db.execute(select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at))
    return [{"id": m.id, "role": m.role, "content": m.content, "headline": m.headline,
             "citations": m.citations, "grounding": m.grounding} for m in result.scalars().all()]


@router.get("/{conversation_id}/export")
async def export_conversation(conversation_id: str, format: str = "md", user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if format != "md":
        raise HTTPException(status_code=400, detail="Unsupported export format; use format=md")
    conv = await db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    result = await db.execute(select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at))
    lines = [f"# {conv.title}", ""]
    for m in result.scalars().all():
        lines.append(f"## {m.role.upper()}")
        lines.append(m.content)
        lines.append("")
    return Response(
        "\n".join(lines),
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="chat-{conv.id[:8]}.md"'},
    )


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str, user_id: str = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    conv = await db.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    await db.delete(conv)
    await db.commit()
    return {"ok": True}
