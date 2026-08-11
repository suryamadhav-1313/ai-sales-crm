"""Email service: list and record outbound emails."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.email import Email
from app.models.user import User
from app.repositories.email_repository import EmailRepository
from app.schemas.email import SendEmailRequest
from app.services import BaseService
from app.services.activity_service import ActivityService


class EmailService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.emails = EmailRepository(session)
        self.activities = ActivityService(session)

    async def list(
        self,
        org_id: uuid.UUID,
        *,
        related_to_type: str | None = None,
        related_to_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 20,
    ):
        offset = (page - 1) * page_size
        items = await self.emails.list_for_org(
            org_id,
            related_to_type=related_to_type,
            related_to_id=related_to_id,
            limit=page_size,
            offset=offset,
        )
        total = await self.emails.count_for_org(
            org_id, related_to_type=related_to_type, related_to_id=related_to_id
        )
        return items, total

    async def get(self, org_id: uuid.UUID, email_id: uuid.UUID) -> Email:
        email = await self.emails.get_for_org(org_id, email_id)
        if email is None:
            raise NotFoundError("Email not found")
        return email

    async def send(self, org_id: uuid.UUID, payload: SendEmailRequest, actor: User) -> Email:
        email = Email(
            org_id=org_id,
            subject=payload.subject,
            body=payload.body,
            from_address=actor.email,
            to=payload.to or [],
            cc=payload.cc or [],
            bcc=payload.bcc or [],
            direction="sent",
            status="sent",
            related_to_type=payload.related_to_type,
            related_to_id=payload.related_to_id,
            sent_at=datetime.now(timezone.utc),
        )
        await self.emails.create(email)
        await self.activities.log(
            org_id=org_id,
            type="email_sent",
            subject=f"Email sent: {email.subject}",
            description=(
                f"{actor.full_name or actor.email} sent email \"{email.subject}\""
                f" to {', '.join(email.to or [])}"
            ),
            user_id=actor.id,
        )
        await self.session.commit()
        return email
