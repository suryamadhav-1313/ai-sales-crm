"""Task service: CRUD for tasks and status transitions."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.task import Task
from app.models.user import User
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.schemas.task import TaskCreate, TaskUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService


class TaskService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.tasks = TaskRepository(session)
        self.users = UserRepository(session)
        self.activities = ActivityService(session)

    async def list(
        self, org_id: uuid.UUID, *, status: str | None = None, page: int = 1, page_size: int = 20
    ):
        offset = (page - 1) * page_size
        items = await self.tasks.list_for_org(org_id, status=status, limit=page_size, offset=offset)
        total = await self.tasks.count_for_org(org_id, status=status)
        return items, total

    async def get(self, org_id: uuid.UUID, task_id: uuid.UUID) -> Task:
        task = await self.tasks.get_for_org(org_id, task_id)
        if task is None:
            raise NotFoundError("Task not found")
        return task

    async def create(self, org_id: uuid.UUID, payload: TaskCreate, actor: User) -> Task:
        task = Task(
            org_id=org_id,
            title=payload.title,
            description=payload.description,
            priority=payload.priority or "medium",
            status="pending",
            due_date=payload.due_date,
            assignee_id=payload.assigned_to_id,
            related_to_type=payload.related_to_type,
            related_to_id=payload.related_to_id,
        )
        await self.tasks.create(task)
        await self.activities.log(
            org_id=org_id,
            type="task_created",
            subject=f"Task created: {task.title}",
            description=f"{actor.full_name or actor.email} created task {task.title}",
            user_id=actor.id,
        )
        await self.session.commit()
        return task

    async def update(
        self, org_id: uuid.UUID, task_id: uuid.UUID, payload: TaskUpdate, actor: User
    ) -> Task:
        task = await self.get(org_id, task_id)
        data = payload.model_dump(exclude_unset=True)
        if "assigned_to_id" in data:
            data["assignee_id"] = data.pop("assigned_to_id")
        if "status" in data:
            if data["status"] == "completed":
                data["completed_at"] = datetime.now(timezone.utc)
            elif data["status"] != "completed":
                data["completed_at"] = None
        for key, value in data.items():
            setattr(task, key, value)
        await self.tasks.update(task)
        await self.activities.log(
            org_id=org_id,
            type="task_updated",
            subject=f"Task updated: {task.title}",
            description=f"{actor.full_name or actor.email} updated task {task.title}",
            user_id=actor.id,
        )
        await self.session.commit()
        return task

    async def set_status(
        self, org_id: uuid.UUID, task_id: uuid.UUID, status: str, actor: User
    ) -> Task:
        return await self.update(org_id, task_id, TaskUpdate(status=status), actor)

    async def delete(self, org_id: uuid.UUID, task_id: uuid.UUID, actor: User) -> None:
        task = await self.get(org_id, task_id)
        await self.tasks.delete(task)
        await self.activities.log(
            org_id=org_id,
            type="task_deleted",
            subject=f"Task deleted: {task.title}",
            description=f"{actor.full_name or actor.email} deleted task {task.title}",
            user_id=actor.id,
        )
        await self.session.commit()
