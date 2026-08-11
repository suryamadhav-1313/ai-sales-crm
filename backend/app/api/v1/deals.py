"""Deal endpoints: org-scoped CRUD, stage moves and pipeline definitions."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import deal_to_frontend, pipeline_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.deal import DealCreate, DealStageMove, DealUpdate
from app.services.auth_service import AuthService
from app.services.deal_service import DealService

router = APIRouter(tags=["deals"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("/deals")
async def list_deals(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
    stage_id: uuid.UUID | None = Query(None, alias="stageId"),
    pipeline_id: str | None = Query(None, alias="pipelineId"),
) -> dict:
    org_id = _require_org(token)
    service = DealService(db)
    items, total = await service.list(org_id, stage_id=stage_id, page=page, page_size=per_page)
    payload = [await deal_to_frontend(db, d) for d in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/deals/{deal_id}")
async def get_deal(
    deal_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DealService(db)
    deal = await service.get(org_id, deal_id)
    return success(await deal_to_frontend(db, deal))


@router.post("/deals")
async def create_deal(
    payload: DealCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DealService(db)
    actor = await _actor(db, token)
    deal = await service.create(org_id, payload, actor)
    return success(await deal_to_frontend(db, deal), message="Deal created")


@router.put("/deals/{deal_id}")
async def update_deal(
    deal_id: uuid.UUID,
    payload: DealUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DealService(db)
    actor = await _actor(db, token)
    deal = await service.update(org_id, deal_id, payload, actor)
    return success(await deal_to_frontend(db, deal), message="Deal updated")


@router.patch("/deals/{deal_id}/stage")
async def update_deal_stage(
    deal_id: uuid.UUID,
    payload: DealStageMove,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DealService(db)
    actor = await _actor(db, token)
    deal = await service.move_stage(org_id, deal_id, payload.stage_id, actor)
    return success(await deal_to_frontend(db, deal), message="Deal stage updated")


@router.delete("/deals/{deal_id}")
async def delete_deal(
    deal_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DealService(db)
    actor = await _actor(db, token)
    await service.delete(org_id, deal_id, actor)
    return success(message="Deal deleted")


@router.get("/pipelines")
async def list_pipelines(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    pipeline = await pipeline_to_frontend(db, org_id)
    return success([pipeline])


@router.get("/pipelines/{pipeline_id}")
async def get_pipeline(
    pipeline_id: str,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    pipeline = await pipeline_to_frontend(db, org_id)
    return success(pipeline)
