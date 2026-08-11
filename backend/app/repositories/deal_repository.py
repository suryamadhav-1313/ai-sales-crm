"""Deal repository (sales opportunities)."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select

from app.models.deal import Deal
from app.repositories import AsyncRepository


class DealRepository(AsyncRepository[Deal]):
    model = Deal

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        stage_id: uuid.UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Deal).where(Deal.org_id == org_id, Deal.deleted_at.is_(None))
        if stage_id:
            stmt = stmt.where(Deal.stage_id == stage_id)
        stmt = stmt.order_by(Deal.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(self, org_id: uuid.UUID, stage_id: uuid.UUID | None = None) -> int:
        stmt = select(func.count()).select_from(Deal).where(
            Deal.org_id == org_id, Deal.deleted_at.is_(None)
        )
        if stage_id:
            stmt = stmt.where(Deal.stage_id == stage_id)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, deal_id: uuid.UUID) -> Deal | None:
        stmt = select(Deal).where(
            Deal.id == deal_id, Deal.org_id == org_id, Deal.deleted_at.is_(None)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
