from __future__ import annotations

from datetime import datetime

from app.models.base import Base, TimestampMixin, UUIDMixin
from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column


class StorageGC(UUIDMixin, TimestampMixin, Base):
    """A storage object that must be deleted once it is safe to do so.

    Rows are written in the same transaction as the state change that makes the
    object unreferenced (a document delete) or that precedes writing it (an
    upload), so a crash never loses the cleanup intent. The drainer deletes the
    object first and only then removes the row, which makes retries idempotent.
    """

    __tablename__ = "storage_gc"

    storage_key: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    reason: Mapped[str] = mapped_column(String, nullable=False)
    not_before: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
