"""Email endpoints: history and send."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import email_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.email import SendEmailRequest
from app.services.auth_service import AuthService
from app.services.email_service import EmailService

router = APIRouter(prefix="/emails", tags=["emails"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_emails(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    related_to_type: str | None = Query(None, alias="relatedToType"),
    related_to_id: uuid.UUID | None = Query(None, alias="relatedToId"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = EmailService(db)
    items, total = await service.list(
        org_id,
        related_to_type=related_to_type,
        related_to_id=related_to_id,
        page=page,
        page_size=per_page,
    )
    payload = [email_to_frontend(e) for e in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/{email_id}")
async def get_email(
    email_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = EmailService(db)
    email = await service.get(org_id, email_id)
    return success(email_to_frontend(email))


@router.post("/send")
async def send_email(
    payload: SendEmailRequest,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = EmailService(db)
    actor = await _actor(db, token)
    email = await service.send(org_id, payload, actor)
    return success(email_to_frontend(email), message="Email sent")
