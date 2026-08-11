"""Shared Pydantic v2 schemas (pagination, health, envelopes)."""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class HealthResponse(BaseModel):
    """Liveness/readiness response payload."""

    status: str = Field(..., description="ok | degraded | error")
    app_name: str
    environment: str
    version: str


class Page(BaseModel):
    """Pagination query parameters."""

    page: int = Field(default=1, ge=1, description="1-based page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated envelope."""

    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int
