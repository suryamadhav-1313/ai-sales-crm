"""Notification service: read/unread tracking for org members."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.notification import Notification
from app.repositories.notification_repository import NotificationRepository
from app.services import BaseService


class NotificationService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.notifications = NotificationRepository(session)

    async def list(
        self,
        org_id: uuid.UUID,
        *,
        user_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 20,
    ):
        offset = (page - 1) * page_size
        items = await self.notifications.list_for_org(
            org_id, user_id=user_id, limit=page_size, offset=offset
        )
        total = await self.notifications.count_for_org(org_id, user_id=user_id)
        return items, total

    async def unread_count(self, org_id: uuid.UUID, user_id: uuid.UUID | None = None) -> int:
        return await self.notifications.count_for_org(org_id, user_id=user_id, unread_only=True)

    async def get(self, org_id: uuid.UUID, notification_id: uuid.UUID) -> Notification:
        notification = await self.notifications.get_for_org(org_id, notification_id)
        if notification is None:
            raise NotFoundError("Notification not found")
        return notification

    async def mark_read(self, org_id: uuid.UUID, notification_id: uuid.UUID) -> Notification:
        notification = await self.get(org_id, notification_id)
        notification.is_read = True
        await self.notifications.update(notification)
        await self.session.commit()
        return notification

    async def mark_all_read(self, org_id: uuid.UUID, user_id: uuid.UUID | None = None) -> None:
        await self.notifications.mark_all_read(org_id, user_id=user_id)
        await self.session.commit()
