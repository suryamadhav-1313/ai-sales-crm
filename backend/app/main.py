"""FastAPI app entrypoint for uvicorn: ``app.main:app``.

Re-exports the application instance created in the ``app`` package init so
the factory runs exactly once.
"""

from __future__ import annotations

from app import app

__all__ = ["app"]
