"""Authentication helpers: JWT creation/verification and current-user deps.

Phase 1 defines the token payload contract and the FastAPI dependencies used
by protected routes. Actual credential verification is wired in Phase 2.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_refresh_token,
)


@dataclass(frozen=True)
class TokenPayload:
    """Decoded JWT access-token claims."""

    sub: str
    org_id: str | None
    role: str | None
    type: str

    @classmethod
    def from_claims(cls, claims: dict[str, Any]) -> "TokenPayload":
        return cls(
            sub=str(claims.get("sub")),
            org_id=claims.get("org_id"),
            role=claims.get("role"),
            type=claims.get("type", "access"),
        )


def build_access_claims(sub: str, *, org_id: str | None, role: str | None) -> dict[str, Any]:
    """Assemble the claims dictionary for an access token."""
    return {"sub": sub, "org_id": org_id, "role": role}


__all__ = [
    "TokenPayload",
    "build_access_claims",
    "create_access_token",
    "create_refresh_token",
    "decode_token",
    "hash_refresh_token",
]
