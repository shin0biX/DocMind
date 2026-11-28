from __future__ import annotations

from app.models.base import Base, TimestampMixin, UUIDMixin
from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column


class UsageLedger(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "usage_ledger"

    user_id: Mapped[str] = mapped_column(String, index=True, nullable=False)
    kind: Mapped[str] = mapped_column(String, nullable=False)
    model: Mapped[str] = mapped_column(String, nullable=False)
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost_usd: Mapped[float | None] = mapped_column(Float, nullable=True)
