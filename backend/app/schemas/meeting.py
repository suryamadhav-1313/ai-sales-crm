"""Meeting schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class MeetingCreate(CamelModel):
    title: str
    description: str | None = None
    type: str = "call"
    start_time: datetime = Field(alias="startTime")
    end_time: datetime = Field(alias="endTime")
    location: str | None = None
    meeting_link: str | None = Field(default=None, alias="meetingLink")
    attendee_ids: list[uuid.UUID] = Field(default_factory=list, alias="attendeeIds")
    related_to_type: str | None = Field(default=None, alias="relatedToType")
    related_to_id: uuid.UUID | None = Field(default=None, alias="relatedToId")
    notes: str | None = None


class MeetingUpdate(CamelModel):
    title: str | None = None
    description: str | None = None
    type: str | None = None
    start_time: datetime | None = Field(default=None, alias="startTime")
    end_time: datetime | None = Field(default=None, alias="endTime")
    location: str | None = None
    meeting_link: str | None = Field(default=None, alias="meetingLink")
    status: str | None = None
    attendee_ids: list[uuid.UUID] | None = Field(default=None, alias="attendeeIds")
    related_to_type: str | None = Field(default=None, alias="relatedToType")
    related_to_id: uuid.UUID | None = Field(default=None, alias="relatedToId")
    notes: str | None = None
