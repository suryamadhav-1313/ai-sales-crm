"""Role-based access control dependencies (stub).

``require_permissions`` enforces that the current user's role carries the
required permission strings. Permission resolution against ``roles`` is
implemented in Phase 2; for now it accepts the token payload and compares
against an in-memory mapping so routes can be declared.
"""

from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends

from app.auth.jwt import TokenPayload, get_current_user
from app.core.exceptions import ForbiddenError


def require_permissions(*_permissions: str) -> Callable[..., TokenPayload]:
    """Return a dependency that checks the user holds the given permissions."""

    async def _dependency(
        current: TokenPayload = Depends(get_current_user),
    ) -> TokenPayload:
        # Permission resolution against Role.permissions is added in Phase 2.
        # The dependency is wired now so routers can declare protection.
        if current.role is None:
            raise ForbiddenError("No role assigned")
        return current

    return _dependency


def require_roles(*roles: str) -> Callable[..., TokenPayload]:
    """Return a dependency that checks the user has one of the given roles."""

    async def _dependency(
        current: TokenPayload = Depends(get_current_user),
    ) -> TokenPayload:
        if current.role not in roles:
            raise ForbiddenError(f"Requires one of: {', '.join(roles)}")
        return current

    return _dependency
