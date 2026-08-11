"""Meeting endpoints: org-scoped CRUD."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import meeting_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.meeting import MeetingCreate, MeetingUpdate
from app.services.auth_service import AuthService
from app.services.meeting_service import MeetingService

router = APIRouter(prefix="/meetings", tags=["meetings"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_meetings(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = MeetingService(db)
    items, total = await service.list(org_id, page=page, page_size=per_page)
    payload = [await meeting_to_frontend(db, m) for m in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/{meeting_id}")
async def get_meeting(
    meeting_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = MeetingService(db)
    meeting = await service.get(org_id, meeting_id)
    return success(await meeting_to_frontend(db, meeting))


@router.post("")
async def create_meeting(
    payload: MeetingCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = MeetingService(db)
    actor = await _actor(db, token)
    meeting = await service.create(org_id, payload, actor)
    return success(await meeting_to_frontend(db, meeting), message="Meeting created")


@router.put("/{meeting_id}")
async def update_meeting(
    meeting_id: uuid.UUID,
    payload: MeetingUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = MeetingService(db)
    actor = await _actor(db, token)
    meeting = await service.update(org_id, meeting_id, payload, actor)
    return success(await meeting_to_frontend(db, meeting), message="Meeting updated")


@router.delete("/{meeting_id}")
async def delete_meeting(
    meeting_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = MeetingService(db)
    actor = await _actor(db, token)
    await service.delete(org_id, meeting_id, actor)
    return success(message="Meeting deleted")
