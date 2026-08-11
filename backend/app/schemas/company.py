"""Company schemas."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class CompanyCreate(CamelModel):
    name: str
    domain: str | None = None
    industry: str | None = None
    size: str | None = None
    website: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    zip_code: str | None = None
    notes: str | None = None
    tags: list[str] = Field(default_factory=list)
    assigned_to_id: uuid.UUID | None = Field(default=None, alias="assignedToId")


class CompanyUpdate(CamelModel):
    name: str | None = None
    domain: str | None = None
    industry: str | None = None
    size: str | None = None
    website: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    zip_code: str | None = None
    notes: str | None = None
    tags: list[str] | None = None
    assigned_to_id: uuid.UUID | None = Field(default=None, alias="assignedToId")
