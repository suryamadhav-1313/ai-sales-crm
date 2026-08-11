"""Meeting repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select

from app.models.meeting import Meeting
from app.repositories import AsyncRepository


class MeetingRepository(AsyncRepository[Meeting]):
    model = Meeting

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = (
            select(Meeting)
            .where(Meeting.org_id == org_id)
            .order_by(Meeting.start_time.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(self, org_id: uuid.UUID) -> int:
        stmt = select(func.count()).select_from(Meeting).where(Meeting.org_id == org_id)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, meeting_id: uuid.UUID) -> Meeting | None:
        stmt = select(Meeting).where(Meeting.id == meeting_id, Meeting.org_id == org_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
