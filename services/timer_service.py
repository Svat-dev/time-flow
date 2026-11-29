"""Timer business logic service."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from models.activity import Activity
from repositories.time_entry_repository import TimeEntryRepository

if TYPE_CHECKING:
    pass


class TimerError(RuntimeError):
    """Timer operation error."""

    pass


class TimerService:
    """Service for timer operations (start, stop, switch)."""

    def __init__(self, repository: TimeEntryRepository) -> None:
        self._repository = repository

    def current(self) -> Activity | None:
        """Get the currently active timer entry."""
        return self._repository.get_active()

    def start(
        self, category_id: int, title: str, description: str | None = None
    ) -> int:
        """Start a new timer. Returns the new entry ID."""
        if self.current() is not None:
            raise TimerError("Сначала завершите текущую активность")
        if not title or not title.strip():
            raise TimerError("Укажите название активности")

        return self._repository.create(
            category_id,
            title.strip(),
            description,
            datetime.now(),
            None,
            "timer",
        )

    def stop(self) -> bool:
        """Stop the active timer. Returns True if a timer was stopped."""
        active = self.current()
        if active is None:
            return False

        now = datetime.now()
        if now <= active.started_at:
            now = active.started_at + timedelta(seconds=1)

        return self._repository.finish(active.id, now)

    def switch(
        self, category_id: int, title: str, description: str | None = None
    ) -> int:
        """Stop current timer and start a new one. Returns new entry ID."""
        self.stop()
        return self.start(category_id, title, description)

    def elapsed_seconds(self) -> int:
        """Get elapsed seconds for the active timer."""
        active = self.current()
        if active is None:
            return 0

        total_seconds = (datetime.now() - active.started_at).total_seconds()
        return max(0, int(total_seconds))

    def elapsed_seconds_until(self, until: datetime) -> int:
        """Get elapsed seconds for the active timer up to a specific time."""
        active = self.current()
        if active is None:
            return 0

        end = min(until, active.ended_at or until)
        return max(0, int((end - active.started_at).total_seconds()))
