"""DEPRECATED: use ``app.api`` and ``app.auth`` instead.

Kept only as a backward-compatible re-export shim. The canonical session and
auth dependencies live in ``app.core.database`` and ``app.auth.jwt``. This
file will be removed.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import DbSession  # noqa: F401
from app.auth.jwt import get_current_user  # noqa: F401

__all__ = ["DbSession", "get_current_user", "AsyncSession", "Depends", "Annotated"]
