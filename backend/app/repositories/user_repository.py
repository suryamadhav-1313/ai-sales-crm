"""User repository."""

from __future__ import annotations

import uuid

from sqlalchemy import select

from app.models.user import User
from app.repositories import AsyncRepository


class UserRepository(AsyncRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email, User.deleted_at.is_(None))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_org(self, org_id: uuid.UUID, limit: int = 100, offset: int = 0):
        stmt = (
            select(User)
            .where(User.org_id == org_id, User.deleted_at.is_(None))
            .order_by(User.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_by_org(self, org_id: uuid.UUID) -> int:
        stmt = select(User).where(User.org_id == org_id, User.deleted_at.is_(None))
        result = await self.session.execute(stmt)
        return len(result.scalars().all())
