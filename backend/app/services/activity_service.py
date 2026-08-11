"""Activity service: writes to the activity feed."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import Activity
from app.repositories import AsyncRepository
from app.services import BaseService


class ActivityRepository(AsyncRepository[Activity]):
    model = Activity


class ActivityService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.repository = ActivityRepository(session)

    async def log(
        self,
        *,
        org_id: uuid.UUID,
        type: str,
        subject: str | None = None,
        description: str | None = None,
        customer_id: uuid.UUID | None = None,
        deal_id: uuid.UUID | None = None,
        user_id: uuid.UUID | None = None,
    ) -> Activity:
        activity = Activity(
            org_id=org_id,
            type=type,
            subject=subject,
            description=description,
            customer_id=customer_id,
            deal_id=deal_id,
            user_id=user_id,
        )
        await self.repository.create(activity)
        await self.session.flush()
        return activity
