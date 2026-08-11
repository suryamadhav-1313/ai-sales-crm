"""Dashboard endpoints: stats, revenue chart, pipeline chart and activity feed."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import success
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


@router.get("/stats")
async def stats(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DashboardService(db)
    result = await service.stats(org_id)
    return success(result.model_dump(by_alias=True))


@router.get("/revenue-chart")
async def revenue_chart(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    period: str = Query("30d"),
) -> dict:
    org_id = _require_org(token)
    service = DashboardService(db)
    months = {"7d": 1, "30d": 1, "90d": 3, "1y": 12}.get(period, 1)
    result = await service.revenue_series(org_id, months=months)
    return success([point.model_dump(by_alias=True) for point in result])


@router.get("/pipeline-chart")
async def pipeline_chart(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DashboardService(db)
    result = await service.pipeline(org_id)
    return success([point.model_dump(by_alias=True) for point in result])


@router.get("/activity-feed")
async def activity_feed(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = DashboardService(db)
    result = await service.activity_feed(org_id)
    return success(result.model_dump(by_alias=True))
