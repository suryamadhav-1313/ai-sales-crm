"""Dashboard statistics schemas.

Uses a camelCase alias generator so ``model_dump(by_alias=True)`` produces the
exact keys the frontend expects (``totalRevenue``, ``thisWeek``, ...).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class DashboardStats(CamelModel):
    total_revenue: float
    revenue_change: float
    active_deals: int
    deals_change: float
    total_leads: int
    leads_change: float
    conversion_rate: float
    conversion_change: float
    total_customers: int
    customers_change: float


class RevenuePoint(CamelModel):
    date: str
    revenue: float
    target: float


class PipelinePoint(CamelModel):
    stage: str
    count: int
    value: float
    color: str


class ActivityItem(CamelModel):
    id: str
    type: str
    description: str
    time: str
    user: str | None


class ActivityFeed(CamelModel):
    today: list[ActivityItem]
    this_week: list[ActivityItem]
