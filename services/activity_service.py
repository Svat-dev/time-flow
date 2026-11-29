"""Activity business logic service."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from models.activity import Activity
from repositories.time_entry_repository import TimeEntryRepository
from services.validation import clean_description, clean_title

# Допуск на расхождение часов: запись «до текущей минуты» ещё не считается будущей.
_FUTURE_TOLERANCE = timedelta(minutes=1)


class ActivityValidationError(ValueError):
    """Activity validation error."""


class ActivityService:
    """Service for activity/time entry management operations."""

    def __init__(self, repository: TimeEntryRepository) -> None:
        self._repository = repository

    def validate(
        self,
        title: str,
        description: str | None,
        started_at: datetime,
        ended_at: datetime,
        *,
        exclude_id: int | None = None,
    ) -> None:
        """Check all rules for a manual entry. Raises ActivityValidationError.

        Used both before saving and by dialogs, so the user sees the same message
        without losing the entered data.
        """
        clean_title(title, ActivityValidationError)
        clean_description(description, ActivityValidationError)

        if ended_at <= started_at:
            raise ActivityValidationError("Время окончания должно быть позже времени начала")
        if ended_at > datetime.now() + _FUTURE_TOLERANCE:
            raise ActivityValidationError("Нельзя добавлять записи в будущем")

        other = self._repository.find_overlapping(started_at, ended_at, exclude_id)
        if other is not None:
            raise ActivityValidationError(f"Запись пересекается с «{other.title}» ({_span(other)})")

    def list_for_day(self, day: date) -> list[Activity]:
        """Get all activities for a specific day."""
        return self._repository.get_for_day(day)

    def get_by_id(self, entry_id: int) -> Activity | None:
        """Get activity by ID."""
        return self._repository.get_by_id(entry_id)

    def create_manual(
        self,
        category_id: int,
        title: str,
        description: str | None,
        started_at: datetime,
        ended_at: datetime,
    ) -> int:
        """Create a manual time entry and return its ID."""
        self.validate(title, description, started_at, ended_at)
        return self._repository.create(
            category_id,
            title.strip(),
            clean_description(description, ActivityValidationError),
            started_at,
            ended_at,
            "manual",
        )

    def update(
        self,
        entry_id: int,
        category_id: int,
        title: str,
        description: str | None,
        started_at: datetime,
        ended_at: datetime,
    ) -> bool:
        """Update a time entry. Returns True if updated."""
        self.validate(title, description, started_at, ended_at, exclude_id=entry_id)
        return self._repository.update(
            entry_id,
            category_id,
            title.strip(),
            clean_description(description, ActivityValidationError),
            started_at,
            ended_at,
        )

    def delete(self, entry_id: int) -> bool:
        """Delete a time entry. Returns True if deleted."""
        return self._repository.delete(entry_id)


def _span(entry: Activity) -> str:
    """Human-readable interval of an entry for error messages."""
    start = f"{entry.started_at:%d.%m %H:%M}"
    end = f"{entry.ended_at:%H:%M}" if entry.ended_at else "идёт"
    return f"{start}–{end}"
