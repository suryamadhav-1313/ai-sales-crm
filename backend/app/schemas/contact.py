"""Contact schemas (contact methods on a customer)."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class ContactCreate(CamelModel):
    customer_id: uuid.UUID = Field(alias="customerId")
    type: str = "email"
    value: str
    is_primary: bool = False


class ContactUpdate(CamelModel):
    customer_id: uuid.UUID | None = Field(default=None, alias="customerId")
    type: str | None = None
    value: str | None = None
    is_primary: bool | None = None
