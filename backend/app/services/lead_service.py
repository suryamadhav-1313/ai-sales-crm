"""Lead service: CRUD, status transitions and scoring."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.lead import Lead
from app.models.user import User
from app.repositories.lead_repository import LeadRepository
from app.schemas.lead import LeadCreate, LeadUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService

LEAD_SCORE_WEIGHTS = {
    "source": {
        "Referral": 20,
        "LinkedIn": 15,
        "Website": 12,
        "Email Campaign": 10,
        "Conference": 12,
        "Partner": 15,
        "Social Media": 8,
        "Cold Call": 5,
        "Other": 3,
    },
    "status": {
        "new": 10,
        "contacted": 20,
        "qualified": 40,
        "proposal": 60,
        "negotiation": 75,
        "won": 90,
    },
    "has_company": 15,
    "has_job_title": 10,
    "has_phone": 8,
    "has_notes": 5,
}


class LeadService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.leads = LeadRepository(session)
        self.activities = ActivityService(session)

    async def list(
        self,
        org_id: uuid.UUID,
        *,
        search: str | None = None,
        status: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ):
        offset = (page - 1) * page_size
        items = await self.leads.list_for_org(
            org_id, search=search, status=status, limit=page_size, offset=offset
        )
        total = await self.leads.count_for_org(org_id, search=search, status=status)
        return items, total

    async def get(self, org_id: uuid.UUID, lead_id: uuid.UUID) -> Lead:
        lead = await self.leads.get_for_org(org_id, lead_id)
        if lead is None:
            raise NotFoundError("Lead not found")
        return lead

    async def create(self, org_id: uuid.UUID, payload: LeadCreate, actor: User) -> Lead:
        lead = Lead(
            org_id=org_id,
            name=payload.name,
            email=payload.email,
            phone=payload.phone,
            company_name=payload.company_name,
            job_title=payload.job_title,
            source=payload.source,
            status=payload.status,
            assigned_to_id=payload.assigned_to_id,
            notes=payload.notes,
            tags=payload.tags,
        )
        lead.score = self.score_lead(lead)
        await self.leads.create(lead)
        await self.activities.log(
            org_id=org_id,
            type="lead_created",
            subject=f"Lead {lead.name} created",
            description=f"{actor.full_name or actor.email} created lead {lead.name}",
            customer_id=lead.assigned_to_id,
            user_id=actor.id,
        )
        await self.session.commit()
        return lead

    async def update(
        self, org_id: uuid.UUID, lead_id: uuid.UUID, payload: LeadUpdate, actor: User
    ) -> Lead:
        lead = await self.get(org_id, lead_id)
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(lead, key, value)
        lead.score = self.score_lead(lead)
        await self.leads.update(lead)
        await self.activities.log(
            org_id=org_id,
            type="lead_updated",
            subject=f"Lead {lead.name} updated",
            description=f"{actor.full_name or actor.email} updated lead {lead.name}",
            user_id=actor.id,
        )
        await self.session.commit()
        return lead

    async def update_status(
        self, org_id: uuid.UUID, lead_id: uuid.UUID, status: str, actor: User
    ) -> Lead:
        lead = await self.get(org_id, lead_id)
        lead.status = status
        lead.score = self.score_lead(lead)
        await self.leads.update(lead)
        await self.activities.log(
            org_id=org_id,
            type="lead_status_changed",
            subject=f"Lead {lead.name} moved to {status}",
            description=f"{actor.full_name or actor.email} changed lead {lead.name} status to {status}",
            user_id=actor.id,
        )
        await self.session.commit()
        return lead

    async def delete(self, org_id: uuid.UUID, lead_id: uuid.UUID, actor: User) -> None:
        lead = await self.get(org_id, lead_id)
        lead.deleted_at = lead.updated_at
        await self.session.flush()
        await self.activities.log(
            org_id=org_id,
            type="lead_deleted",
            subject=f"Lead {lead.name} deleted",
            description=f"{actor.full_name or actor.email} deleted lead {lead.name}",
            user_id=actor.id,
        )
        await self.session.commit()

    @staticmethod
    def score_lead(lead: Lead) -> int:
        """Deterministic 0-100 heuristic lead score."""
        score = 0
        score += LEAD_SCORE_WEIGHTS["source"].get(lead.source or "Other", 3)
        score += LEAD_SCORE_WEIGHTS["status"].get(lead.status or "new", 10)
        if lead.company_name:
            score += LEAD_SCORE_WEIGHTS["has_company"]
        if lead.job_title:
            score += LEAD_SCORE_WEIGHTS["has_job_title"]
        if lead.phone:
            score += LEAD_SCORE_WEIGHTS["has_phone"]
        if lead.notes:
            score += LEAD_SCORE_WEIGHTS["has_notes"]
        return max(0, min(100, score))
