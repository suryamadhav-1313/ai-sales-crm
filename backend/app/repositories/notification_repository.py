"""Notification repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select, update

from app.models.notification import Notification
from app.repositories import AsyncRepository


class NotificationRepository(AsyncRepository[Notification]):
    model = Notification

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        user_id: uuid.UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Notification).where(Notification.org_id == org_id)
        if user_id:
            stmt = stmt.where(Notification.user_id == user_id)
        stmt = stmt.order_by(Notification.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(
        self, org_id: uuid.UUID, user_id: uuid.UUID | None = None, unread_only: bool = False
    ) -> int:
        stmt = select(func.count()).select_from(Notification).where(Notification.org_id == org_id)
        if user_id:
            stmt = stmt.where(Notification.user_id == user_id)
        if unread_only:
            stmt = stmt.where(Notification.is_read.is_(False))
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def mark_all_read(self, org_id: uuid.UUID, user_id: uuid.UUID | None = None) -> None:
        stmt = (
            update(Notification)
            .where(Notification.org_id == org_id, Notification.is_read.is_(False))
            .values(is_read=True)
        )
        if user_id:
            stmt = stmt.where(Notification.user_id == user_id)
        await self.session.execute(stmt)
        await self.session.flush()
