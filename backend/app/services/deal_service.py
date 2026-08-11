"""Deal service (sales opportunities): CRUD and stage transitions."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.deal import Deal
from app.models.deal_stage import DealStage
from app.models.user import User
from app.repositories.deal_repository import DealRepository
from app.repositories.deal_stage_repository import DealStageRepository
from app.schemas.deal import DealCreate, DealUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService


class DealService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.deals = DealRepository(session)
        self.stages = DealStageRepository(session)
        self.activities = ActivityService(session)

    async def list(
        self,
        org_id: uuid.UUID,
        *,
        stage_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 20,
    ):
        offset = (page - 1) * page_size
        items = await self.deals.list_for_org(
            org_id, stage_id=stage_id, limit=page_size, offset=offset
        )
        total = await self.deals.count_for_org(org_id, stage_id=stage_id)
        return items, total

    async def get(self, org_id: uuid.UUID, deal_id: uuid.UUID) -> Deal:
        deal = await self.deals.get_for_org(org_id, deal_id)
        if deal is None:
            raise NotFoundError("Deal not found")
        return deal

    async def create(self, org_id: uuid.UUID, payload: DealCreate, actor: User) -> Deal:
        deal = Deal(
            org_id=org_id,
            title=payload.title,
            customer_id=payload.customer_id,
            stage_id=payload.stage_id,
            amount=payload.amount,
            currency=payload.currency or "USD",
            expected_close_date=payload.expected_close_date,
            owner_id=payload.owner_id or actor.id,
        )
        await self.deals.create(deal)
        await self.activities.log(
            org_id=org_id,
            type="deal_created",
            subject=f"Deal {deal.title} created",
            description=f"{actor.full_name or actor.email} created deal {deal.title}",
            deal_id=deal.id,
            user_id=actor.id,
        )
        await self.session.commit()
        return deal

    async def update(
        self, org_id: uuid.UUID, deal_id: uuid.UUID, payload: DealUpdate, actor: User
    ) -> Deal:
        deal = await self.get(org_id, deal_id)
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(deal, key, value)
        await self.deals.update(deal)
        await self.activities.log(
            org_id=org_id,
            type="deal_updated",
            subject=f"Deal {deal.title} updated",
            description=f"{actor.full_name or actor.email} updated deal {deal.title}",
            deal_id=deal.id,
            user_id=actor.id,
        )
        await self.session.commit()
        return deal

    async def move_stage(
        self, org_id: uuid.UUID, deal_id: uuid.UUID, stage_id: uuid.UUID, actor: User
    ) -> Deal:
        deal = await self.get(org_id, deal_id)
        stage = await self.stages.get_for_org(org_id, stage_id)
        if stage is None:
            raise NotFoundError("Stage not found")
        deal.stage_id = stage.id
        await self.deals.update(deal)
        await self.activities.log(
            org_id=org_id,
            type="deal_stage_changed",
            subject=f"Deal {deal.title} moved to {stage.name}",
            description=f"{actor.full_name or actor.email} moved deal {deal.title} to {stage.name}",
            deal_id=deal.id,
            user_id=actor.id,
        )
        await self.session.commit()
        return deal

    async def delete(self, org_id: uuid.UUID, deal_id: uuid.UUID, actor: User) -> None:
        deal = await self.get(org_id, deal_id)
        deal.deleted_at = deal.updated_at
        await self.session.flush()
        await self.activities.log(
            org_id=org_id,
            type="deal_deleted",
            subject=f"Deal {deal.title} deleted",
            description=f"{actor.full_name or actor.email} deleted deal {deal.title}",
            deal_id=deal.id,
            user_id=actor.id,
        )
        await self.session.commit()

    async def list_stages(self, org_id: uuid.UUID) -> list[DealStage]:
        return await self.stages.list_for_org(org_id)

    async def create_stage(
        self, org_id: uuid.UUID, name: str, order: int = 0, is_default: bool = False
    ) -> DealStage:
        stage = DealStage(org_id=org_id, name=name, order=order, is_default=is_default)
        await self.stages.create(stage)
        await self.session.commit()
        return stage
