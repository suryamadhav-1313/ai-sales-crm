"""Notification schemas."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class NotificationCreate(CamelModel):
    user_id: uuid.UUID | None = None
    type: str = "system"
    title: str
    message: str | None = None
    link: str | None = None


class UnreadCountResponse(CamelModel):
    count: int
