"""Auth service: registration, login, token refresh and logout."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import TokenPayload, build_access_claims, create_access_token
from app.core.exceptions import BadRequestError, ConflictError, UnauthorizedError
from app.core.security import (
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models.organization import Organization
from app.models.deal_stage import DealStage
from app.models.refresh_token import RefreshToken
from app.models.role import Role
from app.models.user import User
from app.repositories.deal_stage_repository import DealStageRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserUpdateRequest,
)
from app.services import BaseService

DEFAULT_ROLES = ["admin", "manager", "salesperson"]

ADMIN_PERMISSIONS = ["*"]
MANAGER_PERMISSIONS = [
    "customer:read", "customer:write",
    "lead:read", "lead:write",
    "deal:read", "deal:write",
    "dashboard:read", "ai:use",
]
SALESPERSON_PERMISSIONS = [
    "customer:read", "lead:read", "lead:write",
    "deal:read", "dashboard:read", "ai:use",
]


DEFAULT_STAGES = [
    ("lead", 0),
    ("qualified", 1),
    ("proposal", 2),
    ("negotiation", 3),
    ("closed_won", 4),
    ("closed_lost", 5),
]


class AuthService(BaseService):
    """Handles user registration, login, refresh and logout flows."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.users = UserRepository(session)
        self.organizations = OrganizationRepository(session)
        self.roles = RoleRepository(session)
        self.refresh_tokens = RefreshTokenRepository(session)
        self.deal_stages = DealStageRepository(session)

    @staticmethod
    def _build_user_claims(user: User, role_name: str | None) -> dict[str, object]:
        return build_access_claims(
            str(user.id),
            org_id=str(user.org_id) if user.org_id else None,
            role=role_name or "salesperson",
        )

    async def _issue_tokens(self, user: User, role_name: str | None) -> tuple[str, str]:
        access = create_access_token(
            str(user.id),
            extra_claims=self._build_user_claims(user, role_name),
        )
        raw_refresh, token_hash = create_refresh_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        refresh = RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
            revoked=False,
        )
        await self.refresh_tokens.create(refresh)
        return access, raw_refresh

    async def _resolve_role_name(self, user: User) -> str | None:
        if user.role_id is None:
            return None
        role = await self.roles.get(user.role_id)
        return role.name if role else None

    async def _ensure_org_roles(self, org_id: uuid.UUID) -> Role | None:
        admin = None
        for name, perms in zip(
            DEFAULT_ROLES,
            (ADMIN_PERMISSIONS, MANAGER_PERMISSIONS, SALESPERSON_PERMISSIONS),
            strict=True,
        ):
            role = await self.roles.get_by_name(org_id, name)
            if role is None:
                role = Role(name=name, permissions=perms, org_id=org_id)
                await self.roles.create(role)
            if name == "admin":
                admin = role
        return admin

    async def register(self, payload: RegisterRequest) -> tuple[User, str, str, str]:
        if payload.password != payload.password_confirmation:
            raise BadRequestError("Passwords do not match")
        existing = await self.users.get_by_email(payload.email.lower())
        if existing:
            raise ConflictError("Email already registered")

        slug = (payload.workspace_name or "workspace").strip().lower().replace(" ", "-")
        if await self.organizations.get_by_slug(slug):
            raise ConflictError("Workspace name already taken")
        org = Organization(name=payload.workspace_name, slug=slug, plan="free")
        await self.organizations.create(org)
        await self.session.flush()

        admin_role = await self._ensure_org_roles(org.id)
        existing_stages = await self.deal_stages.list_for_org(org.id)
        if not existing_stages:
            for name, order in DEFAULT_STAGES:
                await self.deal_stages.create(
                    DealStage(
                        org_id=org.id,
                        name=name,
                        order=order,
                        is_default=name == "lead",
                    )
                )

        full_name = f"{payload.first_name} {payload.last_name}".strip() or None
        user = User(
            org_id=org.id,
            email=payload.email.lower(),
            hashed_password=hash_password(payload.password),
            full_name=full_name,
            is_active=True,
            role_id=admin_role.id if admin_role else None,
        )
        await self.users.create(user)
        await self.session.commit()

        access, raw_refresh = await self._issue_tokens(user, "admin")
        return user, access, raw_refresh, "admin"

    async def login(self, payload: LoginRequest) -> tuple[User, str, str, str | None]:
        user = await self.users.get_by_email(payload.email.lower())
        if not user or not user.is_active:
            raise UnauthorizedError("Invalid credentials")
        if not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedError("Invalid credentials")
        role_name = await self._resolve_role_name(user)
        access, raw_refresh = await self._issue_tokens(user, role_name)
        return user, access, raw_refresh, role_name

    async def refresh(self, raw_token: str) -> tuple[User, str]:
        token_hash = hash_refresh_token(raw_token)
        token = await self.refresh_tokens.get_by_hash(token_hash)
        if (
            token is None
            or token.revoked
            or token.expires_at < datetime.now(timezone.utc)
        ):
            raise UnauthorizedError("Invalid or expired refresh token")
        user = await self.users.get(token.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("Account no longer active")
        role_name = await self._resolve_role_name(user)
        access = create_access_token(
            str(user.id),
            extra_claims=self._build_user_claims(user, role_name),
        )
        return user, access

    async def logout(self, raw_token: str | None) -> None:
        if raw_token:
            token_hash = hash_refresh_token(raw_token)
            token = await self.refresh_tokens.get_by_hash(token_hash)
            if token is not None:
                token.revoked = True
                await self.session.flush()
        await self.session.commit()

    async def get_user_from_payload(self, payload: TokenPayload) -> User:
        user = await self.users.get(uuid.UUID(payload.sub))
        if user is None or not user.is_active or user.deleted_at is not None:
            raise UnauthorizedError("User no longer exists or is inactive")
        return user

    async def update_profile(self, payload: TokenPayload, update: UserUpdateRequest) -> User:
        user = await self.get_user_from_payload(payload)
        if update.first_name is not None or update.last_name is not None:
            first = update.first_name if update.first_name is not None else (user.full_name or "").split(" ", 1)[0]
            last = update.last_name if update.last_name is not None else ""
            user.full_name = f"{first} {last}".strip()
        elif update.full_name is not None:
            user.full_name = update.full_name
        await self.session.commit()
        return user

    async def change_password(self, payload: TokenPayload, update: ChangePasswordRequest) -> None:
        user = await self.get_user_from_payload(payload)
        if not verify_password(update.current_password, user.hashed_password):
            raise UnauthorizedError("Current password is incorrect")
        user.hashed_password = hash_password(update.new_password)
        await self.session.commit()

    async def reset_password(self, payload: ResetPasswordRequest) -> None:
        # No password-reset token store/mailer in this build.
        raise BadRequestError("Password reset links are not enabled in this environment")
