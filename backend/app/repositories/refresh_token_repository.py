"""Refresh token repository."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import select

from app.models.refresh_token import RefreshToken
from app.repositories import AsyncRepository


class RefreshTokenRepository(AsyncRepository[RefreshToken]):
    model = RefreshToken

    async def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_active_by_user(self, user_id: uuid.UUID) -> RefreshToken | None:
        stmt = (
            select(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked.is_(False),
                RefreshToken.expires_at > datetime.utcnow(),
            )
            .order_by(RefreshToken.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def revoke_all_for_user(self, user_id: uuid.UUID) -> None:
        tokens = await self.get_active_by_user(user_id)
        while tokens:
            tokens.revoked = True
            tokens = await self.get_active_by_user(user_id)
        await self.session.flush()
