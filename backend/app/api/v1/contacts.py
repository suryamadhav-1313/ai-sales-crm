"""Contact endpoints: org-scoped CRUD for customer contact methods."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import contact_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.contact import ContactCreate, ContactUpdate
from app.services.auth_service import AuthService
from app.services.contact_service import ContactService

router = APIRouter(prefix="/contacts", tags=["contacts"])
customer_contacts_router = APIRouter(prefix="/customers", tags=["contacts"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_contacts(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    customer_id: uuid.UUID | None = Query(None, alias="customerId"),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = ContactService(db)
    items, total = await service.list(
        org_id, customer_id=customer_id, page=page, page_size=per_page
    )
    payload = [contact_to_frontend(c) for c in items]
    return success(paginated(payload, total, page, per_page))


@customer_contacts_router.get("/{customer_id}/contacts")
async def list_contacts_by_customer(
    customer_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = ContactService(db)
    items = await service.list_for_customer(org_id, customer_id)
    payload = [contact_to_frontend(c) for c in items]
    return success(payload, message="Contacts retrieved")


@router.post("")
async def create_contact(
    payload: ContactCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = ContactService(db)
    contact = await service.create(org_id, payload)
    return success(contact_to_frontend(contact), message="Contact created")


@router.put("/{contact_id}")
async def update_contact(
    contact_id: uuid.UUID,
    payload: ContactUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = ContactService(db)
    contact = await service.update(org_id, contact_id, payload)
    return success(contact_to_frontend(contact), message="Contact updated")


@router.delete("/{contact_id}")
async def delete_contact(
    contact_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = ContactService(db)
    await service.delete(org_id, contact_id)
    return success(message="Contact deleted")
