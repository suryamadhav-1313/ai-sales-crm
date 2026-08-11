"""DEPRECATED: use ``app.core.config`` instead.

Kept only as a backward-compatible re-export shim. The canonical settings
live in ``app.core.config``. This file will be removed.
"""

from __future__ import annotations

from app.core.config import (  # noqa: F401
    Settings,
    get_settings,
    settings,
)

__all__ = ["Settings", "get_settings", "settings"]
