"""Company service: CRUD for organizations."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.company import Company
from app.models.user import User
from app.repositories.company_repository import CompanyRepository
from app.schemas.company import CompanyCreate, CompanyUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService


class CompanyService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.companies = CompanyRepository(session)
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
        items = await self.companies.list_for_org(
            org_id, search=search, limit=page_size, offset=offset
        )
        total = await self.companies.count_for_org(org_id, search=search)
        return items, total

    async def get(self, org_id: uuid.UUID, company_id: uuid.UUID) -> Company:
        company = await self.companies.get_for_org(org_id, company_id)
        if company is None:
            raise NotFoundError("Company not found")
        return company

    async def create(self, org_id: uuid.UUID, payload: CompanyCreate, actor: User) -> Company:
        company = Company(
            org_id=org_id,
            name=payload.name,
            domain=payload.domain,
            industry=payload.industry,
            size=payload.size,
            website=payload.website,
            phone=payload.phone,
            email=payload.email,
            address=payload.address,
            city=payload.city,
            state=payload.state,
            country=payload.country,
            zip_code=payload.zip_code,
            notes=payload.notes,
            tags=payload.tags,
            owner_id=payload.assigned_to_id,
        )
        await self.companies.create(company)
        await self.activities.log(
            org_id=org_id,
            type="company_created",
            subject=f"Company {company.name} created",
            description=f"{actor.full_name or actor.email} created company {company.name}",
            user_id=actor.id,
        )
        await self.session.commit()
        return company

    async def update(
        self, org_id: uuid.UUID, company_id: uuid.UUID, payload: CompanyUpdate, actor: User
    ) -> Company:
        company = await self.get(org_id, company_id)
        data = payload.model_dump(exclude_unset=True)
        if "assigned_to_id" in data:
            data["owner_id"] = data.pop("assigned_to_id")
        for key, value in data.items():
            setattr(company, key, value)
        await self.companies.update(company)
        await self.activities.log(
            org_id=org_id,
            type="company_updated",
            subject=f"Company {company.name} updated",
            description=f"{actor.full_name or actor.email} updated company {company.name}",
            user_id=actor.id,
        )
        await self.session.commit()
        return company

    async def delete(self, org_id: uuid.UUID, company_id: uuid.UUID, actor: User) -> None:
        company = await self.get(org_id, company_id)
        company.deleted_at = company.updated_at
        await self.session.flush()
        await self.activities.log(
            org_id=org_id,
            type="company_deleted",
            subject=f"Company {company.name} deleted",
            description=f"{actor.full_name or actor.email} deleted company {company.name}",
            user_id=actor.id,
        )
        await self.session.commit()
