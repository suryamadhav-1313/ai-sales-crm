"""JWT bearer scheme used to extract and validate access tokens."""

from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth import TokenPayload, decode_token
from app.core.exceptions import UnauthorizedError

bearer_scheme = HTTPBearer(auto_error=False)


def decode_access_token(raw: str) -> TokenPayload:
    """Decode a raw JWT into a ``TokenPayload`` or raise ``UnauthorizedError``."""
    try:
        claims = decode_token(raw)
    except Exception as exc:  # noqa: BLE001
        raise UnauthorizedError("Invalid or expired token") from exc
    if claims.get("type") != "access":
        raise UnauthorizedError("Not an access token")
    return TokenPayload.from_claims(claims)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> TokenPayload:
    """Dependency returning the authenticated user's token payload."""
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Missing bearer token")
    return decode_access_token(credentials.credentials)
