"""Service layer stub package.

Services contain business logic and own transaction boundaries. In Phase 1
they are minimal placeholders; repositories are injected via the session.
"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession


class BaseService:
    """Base service holding the async session."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
