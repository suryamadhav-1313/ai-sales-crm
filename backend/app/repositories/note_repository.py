"""Note repository (stub)."""

from __future__ import annotations

from app.models.note import Note
from app.repositories import AsyncRepository


class NoteRepository(AsyncRepository[Note]):
    model = Note
