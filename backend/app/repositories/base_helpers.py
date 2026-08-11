"""Pagination helper used by repositories/services."""

from __future__ import annotations

from typing import Sequence, TypeVar

from app.schemas import PaginatedResponse

T = TypeVar("T")


def build_paginated(
    items: Sequence[T], total: int, page: int, page_size: int
) -> PaginatedResponse[T]:
    """Build a ``PaginatedResponse`` envelope."""
    pages = (total + page_size - 1) // page_size if page_size else 0
    return PaginatedResponse(
        items=list(items),
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )
