"""Task schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class TaskCreate(CamelModel):
    title: str
    description: str | None = None
    priority: str = "medium"
    due_date: datetime | None = Field(default=None, alias="dueDate")
    assigned_to_id: uuid.UUID | None = Field(default=None, alias="assignedToId")
    related_to_type: str | None = Field(default=None, alias="relatedToType")
    related_to_id: uuid.UUID | None = Field(default=None, alias="relatedToId")


class TaskUpdate(CamelModel):
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    status: str | None = None
    due_date: datetime | None = Field(default=None, alias="dueDate")
    assigned_to_id: uuid.UUID | None = Field(default=None, alias="assignedToId")
    related_to_type: str | None = Field(default=None, alias="relatedToType")
    related_to_id: uuid.UUID | None = Field(default=None, alias="relatedToId")


class TaskStatusUpdate(CamelModel):
    status: str
