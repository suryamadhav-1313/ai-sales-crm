"""DEPRECATED: canonical middleware is ``app.middleware``.

Re-export shim for backward compatibility. Will be removed.
"""

from __future__ import annotations

from app.middleware import LoggingMiddleware  # noqa: F401

__all__ = ["LoggingMiddleware"]
