"""Company endpoints: org-scoped CRUD with pagination and search."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import company_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.company import CompanyCreate, CompanyUpdate
from app.services.auth_service import AuthService
from app.services.company_service import CompanyService

router = APIRouter(prefix="/companies", tags=["companies"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_companies(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = CompanyService(db)
    items, total = await service.list(org_id, search=search, page=page, page_size=per_page)
    payload = [await company_to_frontend(db, c) for c in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/{company_id}")
async def get_company(
    company_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CompanyService(db)
    company = await service.get(org_id, company_id)
    return success(await company_to_frontend(db, company))


@router.post("")
async def create_company(
    payload: CompanyCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CompanyService(db)
    actor = await _actor(db, token)
    company = await service.create(org_id, payload, actor)
    return success(await company_to_frontend(db, company), message="Company created")


@router.put("/{company_id}")
async def update_company(
    company_id: uuid.UUID,
    payload: CompanyUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CompanyService(db)
    actor = await _actor(db, token)
    company = await service.update(org_id, company_id, payload, actor)
    return success(await company_to_frontend(db, company), message="Company updated")


@router.delete("/{company_id}")
async def delete_company(
    company_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CompanyService(db)
    actor = await _actor(db, token)
    await service.delete(org_id, company_id, actor)
    return success(message="Company deleted")
