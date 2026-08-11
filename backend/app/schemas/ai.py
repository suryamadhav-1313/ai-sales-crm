"""AI schemas."""

from __future__ import annotations

import uuid

from pydantic import BaseModel


class EmailGenerateRequest(BaseModel):
    prompt: str
    context: dict | None = None


class EmailGenerateResponse(BaseModel):
    subject: str
    body: str


class FollowUpRequest(BaseModel):
    customer_id: uuid.UUID | None = None
    deal_id: uuid.UUID | None = None


class FollowUpResponse(BaseModel):
    suggestions: list[str]


class LeadScoreRequest(BaseModel):
    lead_id: uuid.UUID


class LeadScoreResponse(BaseModel):
    score: int
    reasoning: str


class SummarizeRequest(BaseModel):
    text: str
    provider: str = "openai"


class AITextResponse(BaseModel):
    result: str
    provider: str
    model: str | None = None
    tokens_used: int | None = None
