"""Deal + DealStage schemas (sales opportunities)."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class DealStageCreate(CamelModel):
    name: str
    order: int = 0
    is_default: bool = False


class DealStageUpdate(CamelModel):
    name: str | None = None
    order: int | None = None
    is_default: bool | None = None


class DealStageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    order: int
    is_default: bool
    created_at: datetime


class DealCreate(CamelModel):
    title: str
    customer_id: uuid.UUID | None = None
    stage_id: uuid.UUID | None = None
    amount: float | None = Field(default=None, alias="value")
    currency: str = "USD"
    expected_close_date: date | None = None
    owner_id: uuid.UUID | None = Field(default=None, alias="assignedToId")
    pipeline_id: str | None = None
    probability: int | None = None
    source: str | None = None
    tags: list[str] | None = None
    notes: str | None = None


class DealUpdate(CamelModel):
    title: str | None = None
    customer_id: uuid.UUID | None = None
    stage_id: uuid.UUID | None = None
    amount: float | None = Field(default=None, alias="value")
    currency: str | None = None
    expected_close_date: date | None = None
    owner_id: uuid.UUID | None = Field(default=None, alias="assignedToId")


class DealStageMove(CamelModel):
    stage_id: uuid.UUID = Field(alias="stageId")


class DealRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    org_id: uuid.UUID
    title: str
    customer_id: uuid.UUID | None
    stage_id: uuid.UUID | None
    amount: Decimal | None
    currency: str
    expected_close_date: date | None
    owner_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime
