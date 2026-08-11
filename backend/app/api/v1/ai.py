"""AI endpoints: email generation, follow-up suggestions, lead scoring, summarization."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends

from app.api import DbSession
from app.api.envelope import success
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import NotFoundError, UnauthorizedError
from app.models.note import Note
from app.schemas.ai import EmailGenerateRequest, FollowUpRequest
from app.services.ai_service import AIService
from app.services.lead_service import LeadService

router = APIRouter(prefix="/ai", tags=["ai"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


@router.post("/generate-email")
async def generate_email(
    payload: EmailGenerateRequest,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    service = AIService(db)
    result = await service.generate_email(payload.prompt, payload.context)
    return success(result.model_dump(), message="Email generated")


@router.post("/follow-up-suggestions")
async def follow_up_suggestions(
    payload: FollowUpRequest,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    service = AIService(db)
    result = await service.suggest_follow_up(payload.customer_id, payload.deal_id)
    return success(result.model_dump(), message="Suggestions generated")


@router.post("/score-lead/{lead_id}")
async def score_lead(
    lead_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    lead_service = LeadService(db)
    lead = await lead_service.get(org_id, lead_id)
    result = await AIService(db).score_lead(lead)
    return success(result.model_dump(), message="Lead scored")


@router.post("/summarize-note/{note_id}")
async def summarize_note(
    note_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    note = await db.get(Note, note_id)
    if note is None or note.org_id != org_id:
        raise NotFoundError("Note not found")
    result = await AIService(db).summarize_note(note.body or "")
    return success({"summary": result.result}, message="Note summarized")
