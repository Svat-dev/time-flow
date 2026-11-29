"""Analytics business logic service."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from datetime import date, datetime, time, timedelta

from models.activity import Activity
from models.analytics import CategoryAnalytics, DayAnalytics
from repositories.time_entry_repository import TimeEntryRepository


class AnalyticsService:
    """Service for analytics and reporting operations."""

    def __init__(self, repository: TimeEntryRepository) -> None:
        self._repository = repository

    def for_day(self, day: date | str) -> DayAnalytics:
        """Get analytics for a specific day."""
        target = date.fromisoformat(day) if isinstance(day, str) else day
        return self.summarize_day(self._repository.get_for_day(target), target)

    def summarize_day(self, entries: Iterable[Activity], day: date) -> DayAnalytics:
        """Aggregate already loaded entries for a day (no extra DB query)."""
        return self._summarize(entries, day, day)

    def for_date_range(self, start_date: date, end_date: date) -> DayAnalytics:
        """Get aggregated analytics for a date range."""
        entries = self._repository.get_for_range(start_date, end_date)
        return self._summarize(entries, start_date, end_date)

    def for_category_in_range(self, category_id: int, start_date: date, end_date: date) -> int:
        """Get total seconds for a category in a date range."""
        entries = self._repository.get_for_category_in_range(category_id, start_date, end_date)
        start, end, now = _range_bounds(start_date, end_date)
        return sum(_seconds_within(entry, start, end, now) for entry in entries)

    @staticmethod
    def _summarize(entries: Iterable[Activity], start_date: date, end_date: date) -> DayAnalytics:
        start, end, now = _range_bounds(start_date, end_date)

        seconds_by_category: dict[int, int] = defaultdict(int)
        first_entry: dict[int, Activity] = {}
        total_seconds = 0
        activity_count = 0

        for entry in entries:
            seconds = _seconds_within(entry, start, end, now)
            if seconds <= 0:
                continue

            first_entry.setdefault(entry.category_id, entry)
            seconds_by_category[entry.category_id] += seconds
            total_seconds += seconds
            activity_count += 1

        categories = tuple(
            sorted(
                (
                    CategoryAnalytics(
                        category_id=category_id,
                        name=entry.category_name,
                        color=entry.category_color,
                        seconds=seconds_by_category[category_id],
                    )
                    for category_id, entry in first_entry.items()
                ),
                key=lambda category: category.seconds,
                reverse=True,
            )
        )

        return DayAnalytics(
            total_seconds=total_seconds,
            activity_count=activity_count,
            categories=categories,
            top_category=categories[0] if categories else None,
        )


def _range_bounds(start_date: date, end_date: date) -> tuple[datetime, datetime, datetime]:
    """Return (range start, range end exclusive, now)."""
    start = datetime.combine(start_date, time.min)
    end = datetime.combine(end_date + timedelta(days=1), time.min)
    return start, end, datetime.now()


def _seconds_within(entry: Activity, start: datetime, end: datetime, now: datetime) -> int:
    """Seconds of an entry that fall inside [start, end); active entries run until now."""
    entry_end = min(entry.ended_at or now, end)
    entry_start = max(entry.started_at, start)
    return max(0, int((entry_end - entry_start).total_seconds()))
