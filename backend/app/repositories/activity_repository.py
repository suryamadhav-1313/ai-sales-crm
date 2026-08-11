"""Activity repository (stub)."""

from __future__ import annotations

from app.models.activity import Activity
from app.repositories import AsyncRepository


class ActivityRepository(AsyncRepository[Activity]):
    model = Activity
