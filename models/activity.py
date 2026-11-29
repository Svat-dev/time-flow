"""Activity (time entry) domain model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal


@dataclass(frozen=True, slots=True)
class Activity:
    """Activity/time entry entity."""

    id: int
    category_id: int
    category_name: str
    category_color: str
    title: str
    description: str | None
    started_at: datetime
    ended_at: datetime | None
    source: Literal["timer", "manual"]
    created_at: datetime
    updated_at: datetime

    @property
    def is_active(self) -> bool:
        return self.ended_at is None

    @property
    def duration_seconds(self) -> int:
        """Calculate duration in seconds (up to now if active)."""
        end = self.ended_at or datetime.now()
        return max(0, int((end - self.started_at).total_seconds()))

    def duration_seconds_until(self, until: datetime) -> int:
        """Calculate duration up to a specific datetime."""
        end = self.ended_at or until
        end = min(end, until)
        return max(0, int((end - self.started_at).total_seconds()))
