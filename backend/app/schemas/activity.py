"""Activity schemas (stubs)."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ActivityCreate(BaseModel):
    type: str
    subject: str | None = None
    description: str | None = None
    customer_id: uuid.UUID | None = None
    deal_id: uuid.UUID | None = None


class ActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    type: str
    subject: str | None
    created_at: datetime
