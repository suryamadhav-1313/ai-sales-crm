"""Email repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select

from app.models.email import Email
from app.repositories import AsyncRepository


class EmailRepository(AsyncRepository[Email]):
    model = Email

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        related_to_type: str | None = None,
        related_to_id: uuid.UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Email).where(Email.org_id == org_id)
        if related_to_type:
            stmt = stmt.where(Email.related_to_type == related_to_type)
        if related_to_id:
            stmt = stmt.where(Email.related_to_id == related_to_id)
        stmt = stmt.order_by(Email.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(
        self,
        org_id: uuid.UUID,
        related_to_type: str | None = None,
        related_to_id: uuid.UUID | None = None,
    ) -> int:
        stmt = select(func.count()).select_from(Email).where(Email.org_id == org_id)
        if related_to_type:
            stmt = stmt.where(Email.related_to_type == related_to_type)
        if related_to_id:
            stmt = stmt.where(Email.related_to_id == related_to_id)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, email_id: uuid.UUID) -> Email | None:
        stmt = select(Email).where(Email.id == email_id, Email.org_id == org_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
