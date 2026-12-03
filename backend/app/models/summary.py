from __future__ import annotations

from app.models.base import Base, TimestampMixin, UUIDMixin
from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column


class Summary(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "summaries"

    document_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("documents.id", ondelete="CASCADE", deferrable=True, initially="DEFERRED"),
        index=True,
        nullable=False,
    )
    model: Mapped[str] = mapped_column(String, nullable=False)
    prompt_version: Mapped[str] = mapped_column(String, nullable=False)
    result: Mapped[dict] = mapped_column(JSON, nullable=False)
    usage: Mapped[dict | None] = mapped_column(JSON, nullable=True)
