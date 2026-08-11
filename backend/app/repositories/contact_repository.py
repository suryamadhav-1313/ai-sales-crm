"""Contact repository."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select

from app.models.contact import Contact
from app.repositories import AsyncRepository


class ContactRepository(AsyncRepository[Contact]):
    model = Contact

    async def list_for_org(
        self,
        org_id: uuid.UUID,
        *,
        customer_id: uuid.UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ):
        stmt = select(Contact).where(Contact.org_id == org_id, Contact.deleted_at.is_(None))
        if customer_id:
            stmt = stmt.where(Contact.customer_id == customer_id)
        stmt = stmt.order_by(Contact.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def count_for_org(
        self, org_id: uuid.UUID, customer_id: uuid.UUID | None = None
    ) -> int:
        stmt = select(func.count()).select_from(Contact).where(
            Contact.org_id == org_id, Contact.deleted_at.is_(None)
        )
        if customer_id:
            stmt = stmt.where(Contact.customer_id == customer_id)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def get_for_org(self, org_id: uuid.UUID, contact_id: uuid.UUID) -> Contact | None:
        stmt = select(Contact).where(
            Contact.id == contact_id, Contact.org_id == org_id, Contact.deleted_at.is_(None)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def set_primary(self, contact: Contact) -> None:
        if not contact.customer_id:
            return
        stmt = (
            select(Contact)
            .where(
                Contact.customer_id == contact.customer_id,
                Contact.is_primary.is_(True),
                Contact.id != contact.id,
                Contact.deleted_at.is_(None),
            )
            .limit(10)
        )
        result = await self.session.execute(stmt)
        for other in result.scalars().all():
            other.is_primary = False
