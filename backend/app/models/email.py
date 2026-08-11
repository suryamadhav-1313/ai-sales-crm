"""Email entity (sent/received email records)."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models import BaseModel


class Email(BaseModel):
    __tablename__ = "emails"

    org_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    from_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    to: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    cc: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    bcc: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    direction: Mapped[str] = mapped_column(String(20), default="sent", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="sent", nullable=False)
    related_to_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    related_to_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    opened_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
