"""Dashboard service: aggregate stats, revenue series, pipeline and activity feed."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import Activity
from app.models.customer import Customer
from app.models.deal import Deal
from app.models.deal_stage import DealStage
from app.models.lead import Lead
from app.repositories.customer_repository import CustomerRepository
from app.repositories.deal_repository import DealRepository
from app.repositories.lead_repository import LeadRepository
from app.schemas.dashboard import (
    ActivityFeed,
    ActivityItem,
    DashboardStats,
    PipelinePoint,
    RevenuePoint,
)
from app.services import BaseService

PIPELINE_COLORS = {
    "lead": "#6366f1",
    "qualified": "#8b5cf6",
    "proposal": "#0ea5e9",
    "negotiation": "#f59e0b",
    "closed_won": "#22c55e",
    "closed_lost": "#ef4444",
}


class DashboardService(BaseService):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.leads = LeadRepository(session)
        self.deals = DealRepository(session)
        self.customers = CustomerRepository(session)

    @staticmethod
    def _pct_change(current: float, previous: float) -> float:
        if previous == 0:
            return 100.0 if current > 0 else 0.0
        return round(((current - previous) / previous) * 100, 1)

    async def stats(self, org_id: uuid.UUID) -> DashboardStats:
        now = datetime.now(timezone.utc)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        prev_month_start = (month_start - timedelta(days=1)).replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )

        async def totals(model, *filters):
            stmt = select(func.count()).select_from(model).where(*filters)
            return int((await self.session.execute(stmt)).scalar_one())

        async def revenue_between(start, end):
            stmt = (
                select(func.coalesce(func.sum(Deal.amount), 0))
                .where(
                    Deal.org_id == org_id,
                    Deal.deleted_at.is_(None),
                    Deal.stage_id.is_not(None),
                    Deal.created_at >= start,
                    Deal.created_at < end,
                )
                .join(DealStage, Deal.stage_id == DealStage.id)
                .where(DealStage.name == "closed_won")
            )
            return float((await self.session.execute(stmt)).scalar_one())

        total_leads = await totals(Lead, Lead.org_id == org_id, Lead.deleted_at.is_(None))
        new_leads = await totals(
            Lead, Lead.org_id == org_id, Lead.deleted_at.is_(None), Lead.created_at >= month_start
        )
        prev_new_leads = await totals(
            Lead,
            Lead.org_id == org_id,
            Lead.deleted_at.is_(None),
            Lead.created_at >= prev_month_start,
            Lead.created_at < month_start,
        )

        total_customers = await totals(Customer, Customer.org_id == org_id)
        new_customers = await totals(Customer, Customer.org_id == org_id, Customer.created_at >= month_start)
        prev_new_customers = await totals(
            Customer, Customer.org_id == org_id, Customer.created_at >= prev_month_start, Customer.created_at < month_start
        )

        active_deals = await totals(Deal, Deal.org_id == org_id, Deal.deleted_at.is_(None))
        new_deals = await totals(Deal, Deal.org_id == org_id, Deal.deleted_at.is_(None), Deal.created_at >= month_start)
        prev_new_deals = await totals(
            Deal, Deal.org_id == org_id, Deal.deleted_at.is_(None), Deal.created_at >= prev_month_start, Deal.created_at < month_start
        )

        current_revenue = await revenue_between(month_start, now + timedelta(days=1))
        prev_revenue = await revenue_between(prev_month_start, month_start)

        conversion = (new_leads / new_customers) if new_customers else 0.0

        return DashboardStats(
            total_revenue=round(current_revenue, 2),
            revenue_change=self._pct_change(current_revenue, prev_revenue),
            active_deals=active_deals,
            deals_change=self._pct_change(float(new_deals), float(prev_new_deals)),
            total_leads=total_leads,
            leads_change=self._pct_change(float(new_leads), float(prev_new_leads)),
            conversion_rate=round(conversion * 100, 1),
            conversion_change=self._pct_change(float(new_customers), float(prev_new_customers)),
            total_customers=total_customers,
            customers_change=self._pct_change(float(new_customers), float(prev_new_customers)),
        )

    async def revenue_series(self, org_id: uuid.UUID, months: int = 6) -> list[RevenuePoint]:
        now = datetime.now(timezone.utc)
        points: list[RevenuePoint] = []
        for i in range(months - 1, -1, -1):
            month = (now.replace(day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(days=30 * i)).replace(day=1)
            next_month = (month + timedelta(days=32)).replace(day=1)
            stmt = (
                select(func.coalesce(func.sum(Deal.amount), 0))
                .where(
                    Deal.org_id == org_id,
                    Deal.deleted_at.is_(None),
                    Deal.created_at >= month,
                    Deal.created_at < next_month,
                )
                .join(DealStage, Deal.stage_id == DealStage.id)
                .where(DealStage.name == "closed_won")
            )
            revenue = float((await self.session.execute(stmt)).scalar_one())
            points.append(
                RevenuePoint(
                    date=month.strftime("%b"),
                    revenue=round(revenue, 2),
                    target=round(revenue * 1.1, 2),
                )
            )
        return points

    async def pipeline(self, org_id: uuid.UUID) -> list[PipelinePoint]:
        stages = await self.session.execute(
            select(DealStage).where(DealStage.org_id == org_id).order_by(DealStage.order.asc())
        )
        stages = stages.scalars().all()

        counts: dict[uuid.UUID, int] = {}
        values: dict[uuid.UUID, float] = {}
        stmt = (
            select(Deal.stage_id, func.count(Deal.id), func.coalesce(func.sum(Deal.amount), 0))
            .where(Deal.org_id == org_id, Deal.deleted_at.is_(None))
            .group_by(Deal.stage_id)
        )
        for stage_id, count, value in (await self.session.execute(stmt)).all():
            counts[stage_id] = count
            values[stage_id] = float(value)

        return [
            PipelinePoint(
                stage=stage.name,
                count=counts.get(stage.id, 0),
                value=round(values.get(stage.id, 0.0), 2),
                color=PIPELINE_COLORS.get(stage.name, "#64748b"),
            )
            for stage in stages
        ]

    async def activity_feed(self, org_id: uuid.UUID) -> ActivityFeed:
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())

        stmt = (
            select(Activity)
            .where(Activity.org_id == org_id)
            .order_by(Activity.created_at.desc())
            .limit(50)
        )
        activities = (await self.session.execute(stmt)).scalars().all()

        def to_item(a: Activity) -> ActivityItem:
            delta = now - a.created_at.replace(tzinfo=timezone.utc)
            if delta < timedelta(minutes=1):
                time_label = "Just now"
            elif delta < timedelta(hours=1):
                time_label = f"{int(delta.total_seconds() // 60)}m ago"
            elif delta < timedelta(days=1):
                time_label = f"{int(delta.total_seconds() // 3600)}h ago"
            else:
                time_label = a.created_at.strftime("%b %d")
            return ActivityItem(
                id=str(a.id),
                type=a.type,
                description=a.description or a.subject or "",
                time=time_label,
                user=None,
            )

        today = [to_item(a) for a in activities if a.created_at.replace(tzinfo=timezone.utc) >= today_start]
        week = [to_item(a) for a in activities if today_start > a.created_at.replace(tzinfo=timezone.utc) >= week_start]
        return ActivityFeed(today=today, this_week=week)
