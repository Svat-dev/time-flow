"""Validation rules shared by services (single source of truth for limits)."""

from __future__ import annotations

MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 255
MAX_CATEGORY_NAME_LENGTH = 100


def clean_title(title: str, error: type[Exception]) -> str:
    """Return the stripped title or raise ``error`` if it is empty or too long."""
    cleaned = (title or "").strip()
    if not cleaned:
        raise error("Название активности не может быть пустым")
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise error(f"Название не должно превышать {MAX_TITLE_LENGTH} символов")
    return cleaned


def clean_description(description: str | None, error: type[Exception]) -> str | None:
    """Return the stripped description (``None`` if empty) or raise ``error``."""
    cleaned = (description or "").strip()
    if len(cleaned) > MAX_DESCRIPTION_LENGTH:
        raise error(f"Описание не должно превышать {MAX_DESCRIPTION_LENGTH} символов")
    return cleaned or None
