"""Uniform success envelope matching the frontend ``ApiResponse<T>`` contract.

    { "success": true, "message": "...", "data": ... }
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.schemas.user import UserRead


def success(data: Any = None, message: str = "OK") -> dict[str, Any]:
    return {"success": True, "message": message, "data": data}


def user_to_frontend(user: UserRead | Any, role: str | None = None) -> dict[str, Any]:
    """Serialize a user into the frontend ``User`` shape (camelCase keys)."""
    full_name = user.full_name or ""
    parts = full_name.split(" ", 1)
    return {
        "id": str(user.id),
        "email": user.email,
        "firstName": parts[0],
        "lastName": parts[1] if len(parts) > 1 else "",
        "role": role or "salesperson",
        "avatar": None,
        "phone": None,
        "isActive": bool(user.is_active),
        "workspaceId": str(user.org_id) if user.org_id else "",
        "emailVerifiedAt": None,
        "lastLoginAt": user.updated_at.isoformat() if user.updated_at else None,
        "createdAt": user.created_at.isoformat() if user.created_at else None,
        "updatedAt": user.updated_at.isoformat() if user.updated_at else None,
    }


def paginated(items: list[Any], total: int, page: int, page_size: int) -> dict[str, Any]:
    """Shape matching frontend ``PaginatedResponse<T>`` = { data, meta }."""
    last_page = max(1, -(-total // page_size))
    return {
        "data": items,
        "meta": {
            "currentPage": page,
            "perPage": page_size,
            "total": total,
            "lastPage": last_page,
        },
    }


def api_router() -> APIRouter:
    return APIRouter()
