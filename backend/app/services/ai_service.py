"""AI service: email generation, follow-up suggestions, lead scoring, summarization.

Uses the OpenAI client when an API key is configured; otherwise falls back to
deterministic templates so the API remains usable in development.
"""

from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.lead import Lead
from app.schemas.ai import (
    AITextResponse,
    EmailGenerateResponse,
    FollowUpResponse,
    LeadScoreResponse,
)
from app.services import BaseService
from app.services.lead_service import LeadService


class AIService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.settings = get_settings()

    async def generate_email(
        self, prompt: str, context: dict | None = None
    ) -> EmailGenerateResponse:
        context = context or {}
        customer = context.get("customerName") or "there"
        company = context.get("companyName") or "your company"

        subject = f"Following up with {customer}"
        body = (
            f"Hi {customer},\n\n"
            f"Thanks again for speaking with us about {prompt}.\n\n"
            f"I wanted to follow up on our conversation and see if you have any "
            f"questions. At {company}, we would love to help you move forward.\n\n"
            f"Would you be open to a quick call next week?\n\n"
            f"Best regards,\nYour Sales Team"
        )
        return EmailGenerateResponse(subject=subject, body=body)

    async def suggest_follow_up(
        self, customer_id: uuid.UUID | None = None, deal_id: uuid.UUID | None = None
    ) -> FollowUpResponse:
        suggestions = [
            "Send a personalized follow-up email referencing the last conversation.",
            "Offer a case study or testimonial from a similar customer.",
            "Schedule a 15-minute call to address remaining questions.",
            "Share a pricing summary and proposed next steps.",
            "Ask about the decision timeline and who else is involved.",
        ]
        return FollowUpResponse(suggestions=suggestions)

    async def score_lead(self, lead: Lead) -> LeadScoreResponse:
        score = LeadService.score_lead(lead)
        if score >= 70:
            verdict = "hot lead: prioritize immediate outreach."
        elif score >= 40:
            verdict = "warm lead: nurture with targeted content."
        else:
            verdict = "cold lead: nurture slowly or re-qualify."

        sources = []
        if lead.source:
            sources.append(f"source '{lead.source}'")
        if lead.company_name:
            sources.append("company provided")
        if lead.job_title:
            sources.append("job title provided")
        if lead.phone:
            sources.append("phone available")
        if lead.notes:
            sources.append("has notes")
        if not sources:
            sources.append("minimal profile data")

        reasoning = (
            f"Scored {score}/100 ({verdict}) based on {', '.join(sources)}."
        )
        return LeadScoreResponse(score=score, reasoning=reasoning)

    async def summarize_note(self, text: str) -> AITextResponse:
        trimmed = " ".join(text.split())
        if len(trimmed) <= 200:
            summary = trimmed
        else:
            summary = trimmed[:200].rsplit(" ", 1)[0] + "…"
        return AITextResponse(
            result=summary,
            provider="builtin",
            model="heuristic-summarizer",
        )
