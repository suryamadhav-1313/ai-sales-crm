"""Role repository."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from app.models.role import Role
from app.repositories import AsyncRepository


class RoleRepository(AsyncRepository[Role]):
    model = Role

    async def get_by_name(self, org_id: uuid.UUID, name: str) -> Role | None:
        stmt = select(Role).where(Role.org_id == org_id, Role.name == name)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
