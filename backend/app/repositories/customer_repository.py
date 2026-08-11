"""Customer repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, or_, select

from app.models.customer import Customer
from app.repositories import AsyncRepository


class CustomerRepository(AsyncRepository[Customer]):
    model = Customer

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = select(Customer).where(
            Customer.org_id == org_id, Customer.deleted_at.is_(None)
        )
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Customer.name.ilike(like),
                    Customer.email.ilike(like),
                    Customer.company.ilike(like),
                )
            )
        stmt = stmt.order_by(Customer.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(self, org_id: uuid.UUID, search: str | None = None) -> int:
        stmt = select(func.count()).select_from(Customer).where(
            Customer.org_id == org_id, Customer.deleted_at.is_(None)
        )
        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Customer.name.ilike(like),
                    Customer.email.ilike(like),
                    Customer.company.ilike(like),
                )
            )
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, customer_id: uuid.UUID) -> Customer | None:
        stmt = select(Customer).where(
            Customer.id == customer_id,
            Customer.org_id == org_id,
            Customer.deleted_at.is_(None),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
