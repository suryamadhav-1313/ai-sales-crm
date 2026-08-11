"""Lead repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, or_, select

from app.models.lead import Lead
from app.repositories import AsyncRepository


class LeadRepository(AsyncRepository[Lead]):
    model = Lead

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        search: str | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Lead).where(Lead.org_id == org_id, Lead.deleted_at.is_(None))
        if status:
            stmt = stmt.where(Lead.status == status)
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Lead.name.ilike(like),
                    Lead.email.ilike(like),
                    Lead.company_name.ilike(like),
                )
            )
        stmt = stmt.order_by(Lead.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(
        self, org_id: uuid.UUID, search: str | None = None, status: str | None = None
    ) -> int:
        stmt = select(func.count()).select_from(Lead).where(
            Lead.org_id == org_id, Lead.deleted_at.is_(None)
        )
        if status:
            stmt = stmt.where(Lead.status == status)
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Lead.name.ilike(like),
                    Lead.email.ilike(like),
                    Lead.company_name.ilike(like),
                )
            )
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, lead_id: uuid.UUID) -> Lead | None:
        stmt = select(Lead).where(
            Lead.id == lead_id, Lead.org_id == org_id, Lead.deleted_at.is_(None)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
