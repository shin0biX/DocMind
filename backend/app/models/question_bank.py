from __future__ import annotations

from app.models.base import Base, TimestampMixin, UUIDMixin
from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column


class QuestionBank(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "question_banks"

    document_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("documents.id", ondelete="CASCADE", deferrable=True, initially="DEFERRED"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[str] = mapped_column(String, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    source: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, default="processing", nullable=False)
    item_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class QuestionBankItem(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "question_bank_items"

    bank_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("question_banks.id", ondelete="CASCADE", deferrable=True, initially="DEFERRED"),
        index=True,
        nullable=False,
    )
    ordinal: Mapped[int] = mapped_column(Integer, nullable=False)
    question: Mapped[str] = mapped_column(String, nullable=False)
    answer: Mapped[str | None] = mapped_column(String, nullable=True)
    headline: Mapped[str | None] = mapped_column(String, nullable=True)
    citations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    grounding: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String, default="pending", nullable=False)
