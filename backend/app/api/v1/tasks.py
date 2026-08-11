"""Task endpoints: org-scoped CRUD with status transitions."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query

from app.api import DbSession
from app.api.envelope import paginated, success
from app.api.serializers import task_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.task import TaskCreate, TaskStatusUpdate, TaskUpdate
from app.services.auth_service import AuthService
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _require_org(token: TokenPayload) -> uuid.UUID:
    if token.org_id is None:
        raise UnauthorizedError("Token has no organization")
    return uuid.UUID(token.org_id)


async def _actor(db, token: TokenPayload):
    return await AuthService(db).get_user_from_payload(token)


@router.get("")
async def list_tasks(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100, alias="perPage"),
) -> dict:
    org_id = _require_org(token)
    service = TaskService(db)
    items, total = await service.list(org_id, status=status, page=page, page_size=per_page)
    payload = [await task_to_frontend(db, t) for t in items]
    return success(paginated(payload, total, page, per_page))


@router.get("/{task_id}")
async def get_task(
    task_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = TaskService(db)
    task = await service.get(org_id, task_id)
    return success(await task_to_frontend(db, task))


@router.post("")
async def create_task(
    payload: TaskCreate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = TaskService(db)
    actor = await _actor(db, token)
    task = await service.create(org_id, payload, actor)
    return success(await task_to_frontend(db, task), message="Task created")


@router.put("/{task_id}")
async def update_task(
    task_id: uuid.UUID,
    payload: TaskUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = TaskService(db)
    actor = await _actor(db, token)
    task = await service.update(org_id, task_id, payload, actor)
    return success(await task_to_frontend(db, task), message="Task updated")


@router.patch("/{task_id}/status")
async def update_task_status(
    task_id: uuid.UUID,
    payload: TaskStatusUpdate,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = TaskService(db)
    actor = await _actor(db, token)
    task = await service.set_status(org_id, task_id, payload.status, actor)
    return success(await task_to_frontend(db, task), message="Task status updated")


@router.delete("/{task_id}")
async def delete_task(
    task_id: uuid.UUID,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    org_id = _require_org(token)
    service = TaskService(db)
    actor = await _actor(db, token)
    await service.delete(org_id, task_id, actor)
    return success(message="Task deleted")
