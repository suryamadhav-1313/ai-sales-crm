"""Company repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, or_, select

from app.models.company import Company
from app.repositories import AsyncRepository


class CompanyRepository(AsyncRepository[Company]):
    model = Company

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Company).where(Company.org_id == org_id, Company.deleted_at.is_(None))
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Company.name.ilike(like),
                    Company.domain.ilike(like),
                    Company.industry.ilike(like),
                )
            )
        stmt = stmt.order_by(Company.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(self, org_id: uuid.UUID, search: str | None = None) -> int:
        stmt = select(func.count()).select_from(Company).where(
            Company.org_id == org_id, Company.deleted_at.is_(None)
        )
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Company.name.ilike(like),
                    Company.domain.ilike(like),
                    Company.industry.ilike(like),
                )
            )
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, company_id: uuid.UUID) -> Company | None:
        stmt = select(Company).where(
            Company.id == company_id, Company.org_id == org_id, Company.deleted_at.is_(None)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
