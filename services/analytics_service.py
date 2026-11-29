"""Analytics business logic service."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import TYPE_CHECKING, Any

from models.analytics import CategoryAnalytics, DayAnalytics
from repositories.time_entry_repository import TimeEntryRepository

if TYPE_CHECKING:
    pass


class AnalyticsService:
    """Service for analytics and reporting operations."""

    def __init__(self, repository: TimeEntryRepository) -> None:
        self._repository = repository

    def for_day(self, day: date | str) -> DayAnalytics:
        """Get analytics for a specific day."""
        target = date.fromisoformat(day) if isinstance(day, str) else day

        start = datetime.combine(target, time.min)
        end = start + timedelta(days=1)

        entries = self._repository.get_all_between(start, end)

        totals: dict[int, dict[str, Any]] = {}
        total_seconds = 0
        activity_count = 0

        for entry in entries:
            seconds = entry.duration_seconds_until(end)
            if not seconds:
                continue

            category_id = entry.category_id

            if category_id not in totals:
                totals[category_id] = {
                    "category_id": category_id,
                    "name": entry.category_name,
                    "color": entry.category_color,
                    "seconds": 0,
                }

            totals[category_id]["seconds"] += seconds
            total_seconds += seconds
            activity_count += 1

        categories = tuple(
            sorted(
                (
                    CategoryAnalytics(
                        category_id=v["category_id"],
                        name=v["name"],
                        color=v["color"],
                        seconds=v["seconds"],
                    )
                    for v in totals.values()
                ),
                key=lambda c: c.seconds,
                reverse=True,
            )
        )

        return DayAnalytics(
            total_seconds=total_seconds,
            activity_count=activity_count,
            categories=categories,
            top_category=categories[0] if categories else None,
        )

    def for_date_range(self, start_date: date, end_date: date) -> DayAnalytics:
        """Get aggregated analytics for a date range."""
        start = datetime.combine(start_date, time.min)
        end = datetime.combine(end_date, time.max)

        entries = self._repository.get_all_between(start, end)

        totals: dict[int, dict[str, Any]] = {}
        total_seconds = 0
        activity_count = 0

        for entry in entries:
            seconds = entry.duration_seconds_until(end)
            if not seconds:
                continue

            category_id = entry.category_id

            if category_id not in totals:
                totals[category_id] = {
                    "category_id": category_id,
                    "name": entry.category_name,
                    "color": entry.category_color,
                    "seconds": 0,
                }

            totals[category_id]["seconds"] += seconds
            total_seconds += seconds
            activity_count += 1

        categories = tuple(
            sorted(
                (
                    CategoryAnalytics(
                        category_id=v["category_id"],
                        name=v["name"],
                        color=v["color"],
                        seconds=v["seconds"],
                    )
                    for v in totals.values()
                ),
                key=lambda c: c.seconds,
                reverse=True,
            )
        )

        return DayAnalytics(
            total_seconds=total_seconds,
            activity_count=activity_count,
            categories=categories,
            top_category=categories[0] if categories else None,
        )

    def for_category_in_range(
        self, category_id: int, start_date: date, end_date: date
    ) -> int:
        """Get total seconds for a category in a date range."""
        entries = self._repository.get_for_category_in_range(
            category_id, start_date, end_date
        )

        total = 0
        end = datetime.combine(end_date, time.max)

        for entry in entries:
            seconds = entry.duration_seconds_until(end)
            total += seconds

        return total
