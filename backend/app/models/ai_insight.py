import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Index, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TenantScopedModel


class AIInsight(TenantScopedModel):
    __tablename__ = "ai_insights"
    __table_args__ = (
        Index("idx_ai_insights_entity", "tenant_id", "entity_type", "entity_id"),
        Index("idx_ai_insights_type", "tenant_id", "insight_type"),
        Index("idx_ai_insights_expires", "expires_at"),
    )

    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    insight_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_accepted: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
