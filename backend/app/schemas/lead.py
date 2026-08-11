"""Lead schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class LeadCreate(CamelModel):
    name: str
    email: EmailStr | None = None
    phone: str | None = None
    company_name: str | None = None
    job_title: str | None = None
    source: str = "Other"
    status: str = "new"
    assigned_to_id: uuid.UUID | None = None
    notes: str | None = None
    tags: list[str] = Field(default_factory=list)


class LeadUpdate(CamelModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    company_name: str | None = None
    job_title: str | None = None
    source: str | None = None
    status: str | None = None
    assigned_to_id: uuid.UUID | None = None
    notes: str | None = None
    tags: list[str] | None = None


class LeadStatusUpdate(CamelModel):
    status: str


class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    email: EmailStr | None
    phone: str | None
    company_name: str | None
    job_title: str | None
    source: str
    status: str
    score: int
    assigned_to_id: uuid.UUID | None
    notes: str | None
    tags: list[str]
    created_at: datetime
    updated_at: datetime
