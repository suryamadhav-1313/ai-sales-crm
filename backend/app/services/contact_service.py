"""Contact service: CRUD for customer contact methods."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.contact import Contact
from app.models.customer import Customer
from app.repositories.contact_repository import ContactRepository
from app.repositories.customer_repository import CustomerRepository
from app.schemas.contact import ContactCreate, ContactUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService


class ContactService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.contacts = ContactRepository(session)
        self.customers = CustomerRepository(session)
        self.activities = ActivityService(session)

    async def _ensure_customer(self, org_id: uuid.UUID, customer_id: uuid.UUID) -> Customer:
        customer = await self.customers.get_for_org(org_id, customer_id)
        if customer is None:
            raise NotFoundError("Customer not found")
        return customer

    async def list(
        self,
        org_id: uuid.UUID,
        *,
        customer_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 50,
    ):
        offset = (page - 1) * page_size
        items = await self.contacts.list_for_org(
            org_id, customer_id=customer_id, limit=page_size, offset=offset
        )
        total = await self.contacts.count_for_org(org_id, customer_id=customer_id)
        return items, total

    async def list_for_customer(self, org_id: uuid.UUID, customer_id: uuid.UUID):
        await self._ensure_customer(org_id, customer_id)
        return await self.contacts.list_for_org(org_id, customer_id=customer_id)

    async def get(self, org_id: uuid.UUID, contact_id: uuid.UUID) -> Contact:
        contact = await self.contacts.get_for_org(org_id, contact_id)
        if contact is None:
            raise NotFoundError("Contact not found")
        return contact

    async def create(self, org_id: uuid.UUID, payload: ContactCreate) -> Contact:
        if payload.customer_id:
            await self._ensure_customer(org_id, payload.customer_id)
        contact = Contact(
            org_id=org_id,
            customer_id=payload.customer_id,
            type=payload.type or "other",
            value=payload.value,
            is_primary=bool(payload.is_primary),
        )
        if contact.is_primary:
            await self.contacts.set_primary(contact)
        await self.contacts.create(contact)
        await self.session.commit()
        return contact

    async def update(
        self, org_id: uuid.UUID, contact_id: uuid.UUID, payload: ContactUpdate
    ) -> Contact:
        contact = await self.get(org_id, contact_id)
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(contact, key, value)
        if contact.is_primary:
            await self.contacts.set_primary(contact)
        await self.contacts.update(contact)
        await self.session.commit()
        return contact

    async def delete(self, org_id: uuid.UUID, contact_id: uuid.UUID) -> None:
        contact = await self.get(org_id, contact_id)
        contact.deleted_at = contact.updated_at
        await self.session.flush()
        await self.session.commit()
