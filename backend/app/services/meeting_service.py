"""Meeting service: CRUD for meetings and scheduling."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.meeting import Meeting
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.user_repository import UserRepository
from app.schemas.meeting import MeetingCreate, MeetingUpdate
from app.services import BaseService
from app.services.activity_service import ActivityService


class MeetingService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.meetings = MeetingRepository(session)
        self.users = UserRepository(session)
        self.activities = ActivityService(session)

    async def list(self, org_id: uuid.UUID, *, page: int = 1, page_size: int = 20):
        offset = (page - 1) * page_size
        items = await self.meetings.list_for_org(org_id, limit=page_size, offset=offset)
        total = await self.meetings.count_for_org(org_id)
        return items, total

    async def get(self, org_id: uuid.UUID, meeting_id: uuid.UUID) -> Meeting:
        meeting = await self.meetings.get_for_org(org_id, meeting_id)
        if meeting is None:
            raise NotFoundError("Meeting not found")
        return meeting

    async def _resolve_attendees(self, org_id: uuid.UUID, attendee_ids: list[uuid.UUID]) -> list[dict]:
        attendees = []
        for user_id in attendee_ids or []:
            user = await self.users.get(user_id)
            if user is None or user.org_id != org_id:
                continue
            attendees.append(
                {
                    "user_id": str(user.id),
                    "name": user.full_name or user.email,
                    "email": user.email,
                    "status": "pending",
                }
            )
        return attendees

    async def create(self, org_id: uuid.UUID, payload: MeetingCreate, actor: User) -> Meeting:
        attendees = await self._resolve_attendees(org_id, payload.attendee_ids)
        meeting = Meeting(
            org_id=org_id,
            title=payload.title,
            description=payload.description,
            type=payload.type or "call",
            start_time=payload.start_time,
            end_time=payload.end_time,
            location=payload.location,
            meeting_link=payload.meeting_link,
            status="scheduled",
            organizer_id=actor.id,
            attendees=attendees,
            related_to_type=payload.related_to_type,
            related_to_id=payload.related_to_id,
            notes=payload.notes,
        )
        await self.meetings.create(meeting)
        await self.activities.log(
            org_id=org_id,
            type="meeting_created",
            subject=f"Meeting scheduled: {meeting.title}",
            description=f"{actor.full_name or actor.email} scheduled meeting {meeting.title}",
            user_id=actor.id,
        )
        await self.session.commit()
        return meeting

    async def update(
        self, org_id: uuid.UUID, meeting_id: uuid.UUID, payload: MeetingUpdate, actor: User
    ) -> Meeting:
        meeting = await self.get(org_id, meeting_id)
        data = payload.model_dump(exclude_unset=True)
        if data.get("attendee_ids") is not None:
            attendees = await self._resolve_attendees(org_id, data.pop("attendee_ids"))
            meeting.attendees = attendees
        for key, value in data.items():
            setattr(meeting, key, value)
        await self.meetings.update(meeting)
        await self.activities.log(
            org_id=org_id,
            type="meeting_updated",
            subject=f"Meeting updated: {meeting.title}",
            description=f"{actor.full_name or actor.email} updated meeting {meeting.title}",
            user_id=actor.id,
        )
        await self.session.commit()
        return meeting

    async def delete(self, org_id: uuid.UUID, meeting_id: uuid.UUID, actor: User) -> None:
        meeting = await self.get(org_id, meeting_id)
        await self.meetings.delete(meeting)
        await self.activities.log(
            org_id=org_id,
            type="meeting_deleted",
            subject=f"Meeting deleted: {meeting.title}",
            description=f"{actor.full_name or actor.email} deleted meeting {meeting.title}",
            user_id=actor.id,
        )
        await self.session.commit()
