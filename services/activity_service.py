"""Activity business logic service."""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from models.activity import Activity
from repositories.time_entry_repository import TimeEntryRepository

if TYPE_CHECKING:
    pass


class ActivityValidationError(ValueError):
    """Activity validation error."""

    pass


class ActivityService:
    """Service for activity/time entry management operations."""

    def __init__(self, repository: TimeEntryRepository) -> None:
        self._repository = repository

    @staticmethod
    def validate(title: str, started_at: datetime, ended_at: datetime) -> None:
        """Validate activity data. Raises ActivityValidationError on failure."""
        if not title or not title.strip():
            raise ActivityValidationError("Название активности не может быть пустым")
        if len(title.strip()) > 100:
            raise ActivityValidationError("Название не должно превышать 100 символов")
        if ended_at <= started_at:
            raise ActivityValidationError(
                "Время окончания должно быть позже времени начала"
            )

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
        self.validate(title, started_at, ended_at)
        return self._repository.create(
            category_id,
            title.strip(),
            description,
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
        self.validate(title, started_at, ended_at)
        return self._repository.update(
            entry_id, category_id, title.strip(), description, started_at, ended_at
        )

    def delete(self, entry_id: int) -> bool:
        """Delete a time entry. Returns True if deleted."""
        return self._repository.delete(entry_id)
