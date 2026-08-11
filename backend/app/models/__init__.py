"""SQLAlchemy 2.0 declarative base and shared mixins.

All ORM models inherit from ``Base`` and use the ``UUIDMixin`` /
``TimestampMixin`` helpers to keep primary keys and audit columns
consistent.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.core.database import Base


class UUIDMixin:
    """Adds a UUID primary key column ``id``."""

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )


class TimestampMixin:
    """Adds ``created_at`` and ``updated_at`` timestamp columns."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
    )


class BaseModel(Base, UUIDMixin, TimestampMixin):
    """Common base for all domain entities."""

    __abstract__ = True


# Import every model module so its tables register on ``Base.metadata``
# (required for Alembic autogenerate and ``create_all``).
from app.models.activity import Activity  # noqa: F401, E402
from app.models.ai_insight import AIInsight  # noqa: F401, E402
from app.models.ai_interaction import AIInteraction  # noqa: F401, E402
from app.models.audit_log import AuditLog  # noqa: F401, E402
from app.models.company import Company  # noqa: F401, E402
from app.models.contact import Contact  # noqa: F401, E402
from app.models.customer import Customer  # noqa: F401, E402
from app.models.deal import Deal  # noqa: F401, E402
from app.models.deal_stage import DealStage  # noqa: F401, E402
from app.models.email import Email  # noqa: F401, E402
from app.models.lead import Lead  # noqa: F401, E402
from app.models.meeting import Meeting  # noqa: F401, E402
from app.models.note import Note  # noqa: F401, E402
from app.models.notification import Notification  # noqa: F401, E402
from app.models.organization import Organization  # noqa: F401, E402
from app.models.refresh_token import RefreshToken  # noqa: F401, E402
from app.models.role import Role  # noqa: F401, E402
from app.models.tag import Tag, Taggable  # noqa: F401, E402
from app.models.task import Task  # noqa: F401, E402
from app.models.tenant import Tenant  # noqa: F401, E402
from app.models.user import User  # noqa: F401, E402

__all__ = [
    "Activity",
    "AIInsight",
    "AIInteraction",
    "AuditLog",
    "Base",
    "BaseModel",
    "Company",
    "Contact",
    "Customer",
    "Deal",
    "DealStage",
    "Email",
    "Lead",
    "Meeting",
    "Note",
    "Notification",
    "Organization",
    "RefreshToken",
    "Role",
    "Tag",
    "Taggable",
    "Task",
    "Tenant",
    "TimestampMixin",
    "UUIDMixin",
    "User",
]
