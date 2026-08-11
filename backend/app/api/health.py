"""Health and system endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import DbSession
from app.core.config import settings
from app.schemas import HealthResponse

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Liveness probe — always returns ``ok`` if the process is up."""
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        environment=settings.app_env,
        version=settings.project_name,
    )


@router.get("/health/db", response_model=HealthResponse)
async def health_db(session: DbSession) -> HealthResponse:
    """Readiness probe — verifies database connectivity."""
    try:
        await session.execute(text("SELECT 1"))
        status_value = "ok"
    except Exception:
        status_value = "error"
    return HealthResponse(
        status=status_value,
        app_name=settings.app_name,
        environment=settings.app_env,
        version=settings.project_name,
    )
