"""API dependencies shared across routers."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session

# Common dependency aliases used throughout the API layer.
DbSession = Annotated[AsyncSession, Depends(get_session)]
