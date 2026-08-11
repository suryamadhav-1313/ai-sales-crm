"""Task repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select

from app.models.task import Task
from app.repositories import AsyncRepository


class TaskRepository(AsyncRepository[Task]):
    model = Task

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Task).where(Task.org_id == org_id)
        if status:
            stmt = stmt.where(Task.status == status)
        stmt = stmt.order_by(Task.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(self, org_id: uuid.UUID, status: str | None = None) -> int:
        stmt = select(func.count()).select_from(Task).where(Task.org_id == org_id)
        if status:
            stmt = stmt.where(Task.status == status)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, task_id: uuid.UUID) -> Task | None:
        stmt = select(Task).where(Task.id == task_id, Task.org_id == org_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
