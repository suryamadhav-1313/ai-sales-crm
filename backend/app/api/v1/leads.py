"""Lead endpoints: org-scoped CRUD, status transitions and AI scoring."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import lead_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.lead import LeadCreate, LeadStatusUpdate, LeadUpdate
from app.services.auth_service import AuthService
from app.services.lead_service import LeadService

router = APIRouter(prefix="/leads", tags=["leads"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_leads(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    search: str | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = LeadService(db)
    items, total = await service.list(org_id, search=search, status=status, page=page, page_size=per_page)
    payload = [await lead_to_frontend(db, c) for c in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/{lead_id}")
async def get_lead(
    lead_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = LeadService(db)
    lead = await service.get(org_id, lead_id)
    return success(await lead_to_frontend(db, lead))


@router.post("")
async def create_lead(
    payload: LeadCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = LeadService(db)
    actor = await _actor(db, token)
    lead = await service.create(org_id, payload, actor)
    return success(await lead_to_frontend(db, lead), message="Lead created")


@router.put("/{lead_id}")
async def update_lead(
    lead_id: uuid.UUID,
    payload: LeadUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = LeadService(db)
    actor = await _actor(db, token)
    lead = await service.update(org_id, lead_id, payload, actor)
    return success(await lead_to_frontend(db, lead), message="Lead updated")


@router.patch("/{lead_id}/status")
async def update_lead_status(
    lead_id: uuid.UUID,
    payload: LeadStatusUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = LeadService(db)
    actor = await _actor(db, token)
    lead = await service.update_status(org_id, lead_id, payload.status, actor)
    return success(await lead_to_frontend(db, lead), message="Lead status updated")


@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = LeadService(db)
    actor = await _actor(db, token)
    await service.delete(org_id, lead_id, actor)
    return success(message="Lead deleted")
