from __future__ import annotations

from datetime import datetime

from app.models.base import Base
from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column


class UserModelSettings(Base):
    __tablename__ = "user_model_settings"

    user_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.id", ondelete="CASCADE", deferrable=True, initially="DEFERRED"),
        primary_key=True,
    )
    provider: Mapped[str] = mapped_column(String, nullable=False)
    chat_model: Mapped[str] = mapped_column(String, nullable=False)
    fast_model: Mapped[str] = mapped_column(String, nullable=False)
    vision_model: Mapped[str | None] = mapped_column(String, nullable=True)
    encrypted_api_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    key_hint: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
