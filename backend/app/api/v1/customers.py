"""Customer endpoints: org-scoped CRUD with pagination and search."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import customer_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.customer import CustomerCreate, CustomerUpdate
from app.services.auth_service import AuthService
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["customers"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_customers(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = CustomerService(db)
    items, total = await service.list(org_id, search=search, page=page, page_size=per_page)
    payload = [customer_to_frontend(c) for c in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/{customer_id}")
async def get_customer(
    customer_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CustomerService(db)
    customer = await service.get(org_id, customer_id)
    return success(customer_to_frontend(customer))


@router.post("")
async def create_customer(
    payload: CustomerCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CustomerService(db)
    actor = await _actor(db, token)
    customer = await service.create(org_id, payload, actor)
    return success(customer_to_frontend(customer), message="Customer created")


@router.put("/{customer_id}")
async def update_customer(
    customer_id: uuid.UUID,
    payload: CustomerUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CustomerService(db)
    actor = await _actor(db, token)
    customer = await service.update(org_id, customer_id, payload, actor)
    return success(customer_to_frontend(customer), message="Customer updated")


@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = CustomerService(db)
    actor = await _actor(db, token)
    await service.delete(org_id, customer_id, actor)
    return success(message="Customer deleted")
