"""Deal stage repository (pipeline definitions)."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from app.models.deal_stage import DealStage
from app.repositories import AsyncRepository


class DealStageRepository(AsyncRepository[DealStage]):
    model = DealStage

    async def list_for_org(self, org_id: uuid.UUID):
        stmt = (
            select(DealStage)
            .where(DealStage.org_id == org_id)
            .order_by(DealStage.order.asc())
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_for_org(self, org_id: uuid.UUID, stage_id: uuid.UUID) -> DealStage | None:
        stmt = select(DealStage).where(
            DealStage.id == stage_id, DealStage.org_id == org_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
