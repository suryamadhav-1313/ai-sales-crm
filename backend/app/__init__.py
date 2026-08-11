"""FastAPI application factory and entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.middleware import LoggingMiddleware

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Application startup/shutdown lifecycle."""
    configure_logging()
    logger.info("startup", app=settings.app_name, env=settings.app_env)
    yield
    logger.info("shutdown", app=settings.app_name)


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.project_name,
        debug=settings.debug,
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Global request logging
    app.add_middleware(LoggingMiddleware)

    # Uniform error handling
    register_exception_handlers(app)

    # API routes
    from app.api.v1 import api_router

    # Mount at the canonical /api/v1 prefix (OpenAPI/docs) ...
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    # ... and at /api so the nginx-proxied frontend calls resolve too.
    app.include_router(api_router, prefix="/api")

    return app


# Entrypoint instance for `uvicorn app.main:app`.
app = create_app()
