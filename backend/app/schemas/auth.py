"""Auth schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.user import UserRead


def _to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    """Accept camelCase JSON keys (frontend contract) while keeping snake_case attrs."""

    model_config = ConfigDict(populate_by_name=True, alias_generator=_to_camel)


class RegisterRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=8)
    password_confirmation: str = Field(min_length=8)
    first_name: str = ""
    last_name: str = ""
    workspace_name: str = "Default Workspace"


class LoginRequest(CamelModel):
    email: EmailStr
    password: str


class RefreshRequest(CamelModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserRead


class LogoutRequest(CamelModel):
    refresh_token: str | None = None


class ChangePasswordRequest(CamelModel):
    current_password: str
    new_password: str = Field(min_length=8)


class ForgotPasswordRequest(CamelModel):
    email: EmailStr


class ResetPasswordRequest(CamelModel):
    token: str
    password: str = Field(min_length=8)


class UserUpdateRequest(CamelModel):
    full_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class UserReadAuth(UserRead):
    pass
