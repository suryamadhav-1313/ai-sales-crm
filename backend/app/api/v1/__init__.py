"""v1 API router aggregation."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.health import router as health_router
from app.api.v1.ai import router as ai_router
from app.api.v1.auth import router as auth_router
from app.api.v1.companies import router as companies_router
from app.api.v1.contacts import customer_contacts_router
from app.api.v1.contacts import router as contacts_router
from app.api.v1.customers import router as customers_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.deals import router as deals_router
from app.api.v1.emails import router as emails_router
from app.api.v1.leads import router as leads_router
from app.api.v1.meetings import router as meetings_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.tasks import router as tasks_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(customers_router)
api_router.include_router(leads_router)
api_router.include_router(deals_router)
api_router.include_router(dashboard_router)
api_router.include_router(ai_router)
api_router.include_router(companies_router)
api_router.include_router(contacts_router)
api_router.include_router(customer_contacts_router)
api_router.include_router(emails_router)
api_router.include_router(meetings_router)
api_router.include_router(tasks_router)
api_router.include_router(notifications_router)
