"""Customer service: CRUD and listing for an organization."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.customer import Customer
from app.models.user import User
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate, CustomerUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService


class CustomerService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.customers = CustomerRepository(session)
        self.activities = ActivityService(session)

    async def list(
        self,
        org_id: uuid.UUID,
        *,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ):
        offset = (page - 1) * page_size
        items = await self.customers.list_for_org(
            org_id, search=search, limit=page_size, offset=offset
        )
        total = await self.customers.count_for_org(org_id, search=search)
        return items, total

    async def get(self, org_id: uuid.UUID, customer_id: uuid.UUID) -> Customer:
        customer = await self.customers.get_for_org(org_id, customer_id)
        if customer is None:
            raise NotFoundError("Customer not found")
        return customer

    async def create(self, org_id: uuid.UUID, payload: CustomerCreate, actor: User) -> Customer:
        customer = Customer(
            org_id=org_id,
            name=payload.name,
            email=payload.email,
            phone=payload.phone,
            company=payload.company,
            address=payload.address,
            created_by=actor.id,
        )
        await self.customers.create(customer)
        await self.activities.log(
            org_id=org_id,
            type="customer_created",
            subject=f"Customer {customer.name} created",
            description=f"{actor.full_name or actor.email} created customer {customer.name}",
            customer_id=customer.id,
            user_id=actor.id,
        )
        await self.session.commit()
        return customer

    async def update(
        self, org_id: uuid.UUID, customer_id: uuid.UUID, payload: CustomerUpdate, actor: User
    ) -> Customer:
        customer = await self.get(org_id, customer_id)
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(customer, key, value)
        await self.customers.update(customer)
        await self.activities.log(
            org_id=org_id,
            type="customer_updated",
            subject=f"Customer {customer.name} updated",
            description=f"{actor.full_name or actor.email} updated customer {customer.name}",
            customer_id=customer.id,
            user_id=actor.id,
        )
        await self.session.commit()
        return customer

    async def delete(self, org_id: uuid.UUID, customer_id: uuid.UUID, actor: User) -> None:
        customer = await self.get(org_id, customer_id)
        customer.deleted_at = customer.updated_at
        await self.session.flush()
        await self.activities.log(
            org_id=org_id,
            type="customer_deleted",
            subject=f"Customer {customer.name} deleted",
            description=f"{actor.full_name or actor.email} deleted customer {customer.name}",
            customer_id=customer.id,
            user_id=actor.id,
        )
        await self.session.commit()
