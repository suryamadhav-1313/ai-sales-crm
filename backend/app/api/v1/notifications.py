"""Notification endpoints: list, read/unread tracking."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import notification_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.notification import UnreadCountResponse
from app.services.auth_service import AuthService
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_notifications(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = NotificationService(db)
    actor = await _actor(db, token)
    items, total = await service.list(org_id, user_id=actor.id, page=page, page_size=per_page)
    payload = [notification_to_frontend(n) for n in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/unread-count")
async def unread_count(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = NotificationService(db)
    actor = await _actor(db, token)
    count = await service.unread_count(org_id, user_id=actor.id)
    return success(UnreadCountResponse(count=count).model_dump())


@router.patch("/{notification_id}/read")
async def mark_read(
    notification_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = NotificationService(db)
    notification = await service.mark_read(org_id, notification_id)
    return success(notification_to_frontend(notification), message="Notification marked as read")


@router.patch("/read-all")
async def mark_all_read(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = NotificationService(db)
    actor = await _actor(db, token)
    await service.mark_all_read(org_id, user_id=actor.id)
    return success(message="All notifications marked as read")
