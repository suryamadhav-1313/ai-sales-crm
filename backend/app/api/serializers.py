"""Serializers: convert ORM models into the frontend camelCase shapes."""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Company
from app.models.contact import Contact
from app.models.customer import Customer
from app.models.deal import Deal
from app.models.deal_stage import DealStage
from app.models.email import Email
from app.models.lead import Lead
from app.models.meeting import Meeting
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User
from app.repositories.customer_repository import CustomerRepository
from app.repositories.deal_stage_repository import DealStageRepository
from app.repositories.user_repository import UserRepository

NAMESPACE_OID = uuid.UUID("6ba7b812-9dad-11d1-80b4-00c04fd430c8")


def _iso(value) -> str | None:
    return value.isoformat() if value else None


def customer_to_frontend(customer: Customer) -> dict:
    parts = (customer.name or "").split(" ", 1)
    return {
        "id": str(customer.id),
        "firstName": parts[0],
        "lastName": parts[1] if len(parts) > 1 else "",
        "email": customer.email or "",
        "phone": customer.phone,
        "mobile": None,
        "jobTitle": None,
        "companyId": None,
        "companyName": customer.company,
        "avatar": None,
        "tags": [],
        "source": None,
        "notes": customer.address,
        "assignedToId": str(customer.created_by) if customer.created_by else None,
        "assignedToName": None,
        "workspaceId": str(customer.org_id),
        "createdAt": _iso(customer.created_at),
        "updatedAt": _iso(customer.updated_at),
    }


async def lead_to_frontend(session: AsyncSession, lead: Lead) -> dict:
    assignee_name = None
    if lead.assigned_to_id:
        assignee = await UserRepository(session).get(lead.assigned_to_id)
        if assignee:
            assignee_name = assignee.full_name or assignee.email
    return {
        "id": str(lead.id),
        "name": lead.name or "",
        "email": lead.email or "",
        "phone": lead.phone,
        "companyName": lead.company_name,
        "jobTitle": lead.job_title,
        "source": lead.source or "Other",
        "status": lead.status or "new",
        "score": lead.score or 0,
        "assignedToId": str(lead.assigned_to_id) if lead.assigned_to_id else None,
        "assignedToName": assignee_name,
        "notes": lead.notes,
        "tags": lead.tags or [],
        "workspaceId": str(lead.org_id),
        "createdAt": _iso(lead.created_at),
        "updatedAt": _iso(lead.updated_at),
    }


async def deal_to_frontend(session: AsyncSession, deal: Deal) -> dict:
    stage = None
    if deal.stage_id:
        stage = await DealStageRepository(session).get_for_org(deal.org_id, deal.stage_id)
    owner = await UserRepository(session).get(deal.owner_id) if deal.owner_id else None
    customer = (
        await CustomerRepository(session).get_for_org(deal.org_id, deal.customer_id)
        if deal.customer_id
        else None
    )
    probability = 100 if stage and stage.name == "closed_won" else 0
    if stage:
        probability = min(100, max(5, 10 + stage.order * 20))
    return {
        "id": str(deal.id),
        "title": deal.title,
        "value": float(deal.amount) if deal.amount is not None else 0.0,
        "currency": deal.currency or "USD",
        "stageId": str(deal.stage_id) if deal.stage_id else "",
        "stageName": stage.name if stage else "",
        "pipelineId": str(uuid.uuid5(NAMESPACE_OID, str(deal.org_id))),
        "pipelineName": "Sales Pipeline",
        "customerId": str(deal.customer_id) if deal.customer_id else None,
        "customerName": customer.name if customer else None,
        "companyId": None,
        "companyName": None,
        "assignedToId": str(deal.owner_id) if deal.owner_id else "",
        "assignedToName": owner.full_name or owner.email if owner else "",
        "probability": probability,
        "expectedCloseDate": _iso(deal.expected_close_date),
        "closedAt": None,
        "source": None,
        "tags": [],
        "notes": None,
        "workspaceId": str(deal.org_id),
        "createdAt": _iso(deal.created_at),
        "updatedAt": _iso(deal.updated_at),
    }


async def pipeline_to_frontend(session: AsyncSession, org_id: uuid.UUID) -> dict:
    stages = await DealStageRepository(session).list_for_org(org_id)
    return {
        "id": str(uuid.uuid5(NAMESPACE_OID, str(org_id))),
        "name": "Sales Pipeline",
        "description": None,
        "stages": [
            {
                "id": str(stage.id),
                "name": stage.name,
                "pipelineId": str(uuid.uuid5(NAMESPACE_OID, str(org_id))),
                "order": stage.order,
                "color": _stage_color(stage),
                "probability": min(100, max(5, 10 + stage.order * 20)),
            }
            for stage in stages
        ],
        "workspaceId": str(org_id),
        "isDefault": True,
        "createdAt": None,
        "updatedAt": None,
    }


def _stage_color(stage: DealStage) -> str:
    colors = {
        "lead": "#6366f1",
        "qualified": "#8b5cf6",
        "proposal": "#0ea5e9",
        "negotiation": "#f59e0b",
        "closed_won": "#22c55e",
        "closed_lost": "#ef4444",
    }
    return colors.get(stage.name, "#64748b")


async def _user_name(session: AsyncSession, user_id: uuid.UUID | None) -> str | None:
    if not user_id:
        return None
    user = await UserRepository(session).get(user_id)
    return user.full_name or user.email if user else None


async def company_to_frontend(session: AsyncSession, company: Company) -> dict:
    owner_name = await _user_name(session, company.owner_id)
    return {
        "id": str(company.id),
        "name": company.name,
        "domain": company.domain,
        "logo": company.logo_url,
        "industry": company.industry,
        "size": company.size,
        "website": company.website,
        "phone": company.phone,
        "email": company.email,
        "address": company.address,
        "city": company.city,
        "state": company.state,
        "country": company.country,
        "zipCode": company.zip_code,
        "notes": company.notes,
        "tags": company.tags or [],
        "assignedToId": str(company.owner_id) if company.owner_id else None,
        "assignedToName": owner_name,
        "workspaceId": str(company.org_id),
        "createdAt": _iso(company.created_at),
        "updatedAt": _iso(company.updated_at),
    }


def contact_to_frontend(contact: Contact) -> dict:
    return {
        "id": str(contact.id),
        "customerId": str(contact.customer_id) if contact.customer_id else "",
        "type": contact.type or "other",
        "value": contact.value,
        "isPrimary": bool(contact.is_primary),
        "workspaceId": str(contact.org_id),
        "createdAt": _iso(contact.created_at),
        "updatedAt": _iso(contact.updated_at),
    }


def email_to_frontend(email: Email) -> dict:
    return {
        "id": str(email.id),
        "subject": email.subject,
        "body": email.body,
        "from": email.from_address,
        "to": email.to or [],
        "cc": email.cc or [],
        "bcc": email.bcc or [],
        "direction": email.direction or "sent",
        "status": email.status or "sent",
        "relatedToType": email.related_to_type,
        "relatedToId": str(email.related_to_id) if email.related_to_id else None,
        "sentAt": _iso(email.sent_at),
        "openedAt": _iso(email.opened_at),
        "workspaceId": str(email.org_id),
        "createdAt": _iso(email.created_at),
        "updatedAt": _iso(email.updated_at),
    }


async def meeting_to_frontend(session: AsyncSession, meeting: Meeting) -> dict:
    organizer_name = await _user_name(session, meeting.organizer_id)
    attendees = []
    for item in meeting.attendees or []:
        attendees.append(
            {
                "id": str(uuid.uuid4()),
                "userId": str(item.get("user_id", "")),
                "name": item.get("name", ""),
                "email": item.get("email", ""),
                "status": item.get("status", "pending"),
            }
        )
    return {
        "id": str(meeting.id),
        "title": meeting.title,
        "description": meeting.description,
        "type": meeting.type or "call",
        "startTime": _iso(meeting.start_time),
        "endTime": _iso(meeting.end_time),
        "location": meeting.location,
        "meetingLink": meeting.meeting_link,
        "status": meeting.status or "scheduled",
        "organizerId": str(meeting.organizer_id) if meeting.organizer_id else "",
        "organizerName": organizer_name or "",
        "attendees": attendees,
        "relatedToType": meeting.related_to_type,
        "relatedToId": str(meeting.related_to_id) if meeting.related_to_id else None,
        "notes": meeting.notes,
        "workspaceId": str(meeting.org_id),
        "createdAt": _iso(meeting.created_at),
        "updatedAt": _iso(meeting.updated_at),
    }


async def task_to_frontend(session: AsyncSession, task: Task) -> dict:
    assignee_name = await _user_name(session, task.assignee_id)
    return {
        "id": str(task.id),
        "title": task.title,
        "description": task.description,
        "status": task.status or "pending",
        "priority": task.priority or "medium",
        "dueDate": _iso(task.due_date),
        "completedAt": _iso(task.completed_at),
        "assignedToId": str(task.assignee_id) if task.assignee_id else "",
        "assignedToName": assignee_name or "",
        "relatedToType": task.related_to_type,
        "relatedToId": str(task.related_to_id) if task.related_to_id else None,
        "workspaceId": str(task.org_id),
        "createdAt": _iso(task.created_at),
        "updatedAt": _iso(task.updated_at),
    }


def notification_to_frontend(notification: Notification) -> dict:
    return {
        "id": str(notification.id),
        "type": notification.type or "system",
        "title": notification.title,
        "message": notification.message,
        "isRead": bool(notification.is_read),
        "link": notification.link,
        "userId": str(notification.user_id) if notification.user_id else "",
        "workspaceId": str(notification.org_id),
        "createdAt": _iso(notification.created_at),
    }
