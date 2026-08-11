"""General-purpose utilities."""

from __future__ import annotations

import uuid


def generate_uuid() -> uuid.UUID:
    """Generate a new UUID4."""
    return uuid.uuid4()


def slugify(value: str) -> str:
    """Convert a string to a URL-safe slug (lowercase, dashes)."""
    import re

    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "untitled"
