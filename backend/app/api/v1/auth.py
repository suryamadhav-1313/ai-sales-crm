"""Auth endpoints: register, login, logout, me, profile and password management."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api import DbSession
from app.api.envelope import success, user_to_frontend
from app.auth import TokenPayload
from app.auth.jwt import get_current_user
from app.core.exceptions import UnauthorizedError
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserUpdateRequest,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
async def register(payload: RegisterRequest, db: DbSession) -> dict:
    service = AuthService(db)
    user, access, _refresh, role = await service.register(payload)
    return success(
        {"user": user_to_frontend(user, role), "token": access},
        message="Registration successful",
    )


@router.post("/login")
async def login(payload: LoginRequest, db: DbSession) -> dict:
    service = AuthService(db)
    user, access, _refresh, role = await service.login(payload)
    return success(
        {"user": user_to_frontend(user, role), "token": access},
        message="Login successful",
    )


@router.post("/logout")
async def logout(payload: LogoutRequest | None = None, db: DbSession = None) -> dict:
    service = AuthService(db)
    await service.logout(payload.refresh_token if payload else None)
    return success(message="Logged out")


@router.get("/me")
async def me(
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    service = AuthService(db)
    user = await service.get_user_from_payload(token)
    return success(user_to_frontend(user, token.role), message="OK")


@router.post("/refresh")
async def refresh(payload: RefreshRequest, db: DbSession) -> dict:
    service = AuthService(db)
    user, access = await service.refresh(payload.refresh_token)
    return success({"token": access, "user": user_to_frontend(user)}, message="Token refreshed")


@router.post("/forgot-password")
async def forgot_password(payload: ForgotPasswordRequest, db: DbSession) -> dict:
    # No mailer configured: return success without sending (dev behavior).
    return success(message="If the email exists, a reset link has been sent")


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest, db: DbSession) -> dict:
    service = AuthService(db)
    await service.reset_password(payload)
    return success(message="Password has been reset")


@router.put("/profile")
async def update_profile(
    payload: UserUpdateRequest,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    service = AuthService(db)
    user = await service.update_profile(token, payload)
    return success(user_to_frontend(user, token.role), message="Profile updated")


@router.put("/password")
async def update_password(
    payload: ChangePasswordRequest,
    token: TokenPayload = Depends(get_current_user),
    db: DbSession = None,
) -> dict:
    service = AuthService(db)
    await service.change_password(token, payload)
    return success(message="Password updated")
