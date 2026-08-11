"""Organization repository."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from app.models.organization import Organization
from app.repositories import AsyncRepository


class OrganizationRepository(AsyncRepository[Organization]):
    model = Organization

    async def get_by_slug(self, slug: str) -> Organization | None:
        stmt = select(Organization).where(Organization.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, org_id: uuid.UUID) -> Organization | None:
        return await self.get(org_id)
