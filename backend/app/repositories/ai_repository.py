"""AI interaction repository (stub)."""

from __future__ import annotations

from app.models.ai_interaction import AIInteraction
from app.repositories import AsyncRepository


class AIRepository(AsyncRepository[AIInteraction]):
    model = AIInteraction
