"""Timer business logic service."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

from models.activity import Activity
from repositories.time_entry_repository import TimeEntryRepository
from services.validation import clean_description, clean_title


class TimerError(RuntimeError):
    """Timer operation error."""


class TimerService:
    """Service for timer operations (start, stop, switch)."""

    def __init__(self, repository: TimeEntryRepository) -> None:
        self._repository = repository

    def current(self) -> Activity | None:
        """Get the currently active timer entry."""
        return self._repository.get_active()

    def start(self, category_id: int, title: str, description: str | None = None) -> int:
        """Start a new timer. Returns the new entry ID."""
        cleaned_title = clean_title(title, TimerError)
        cleaned_description = clean_description(description, TimerError)

        if self.current() is not None:
            raise TimerError("Сначала завершите текущую активность")

        try:
            return self._repository.create(
                category_id,
                cleaned_title,
                cleaned_description,
                datetime.now(),
                None,
                "timer",
            )
        except sqlite3.IntegrityError as error:
            # Срабатывает уникальный индекс «одна идущая запись».
            raise TimerError("Сначала завершите текущую активность") from error

    def stop(self) -> bool:
        """Stop the active timer. Returns True if a timer was stopped."""
        active = self.current()
        if active is None:
            return False

        now = datetime.now()
        if now <= active.started_at:
            now = active.started_at + timedelta(seconds=1)

        return self._repository.finish(active.id, now)

    def switch(self, category_id: int, title: str, description: str | None = None) -> int:
        """Stop current timer and start a new one. Returns new entry ID.

        The new data is validated first, so a bad title does not stop the old timer.
        """
        clean_title(title, TimerError)
        clean_description(description, TimerError)
        self.stop()
        return self.start(category_id, title, description)
