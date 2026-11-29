"""Analytics domain models."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CategoryAnalytics:
    """Per-category analytics for a time period."""

    category_id: int
    name: str
    color: str
    seconds: int

    @property
    def formatted_duration(self) -> str:
        return format_duration(self.seconds)


@dataclass(frozen=True, slots=True)
class DayAnalytics:
    """Daily analytics aggregation."""

    total_seconds: int
    activity_count: int
    categories: tuple[CategoryAnalytics, ...]
    top_category: CategoryAnalytics | None

    @property
    def formatted_total(self) -> str:
        return format_duration(self.total_seconds)


def format_duration(seconds: int) -> str:
    """Format seconds as human-readable duration."""
    seconds = max(0, seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes = remainder // 60

    if hours:
        return f"{hours} ч {minutes} мин"
    if seconds and not minutes:
        return "< 1 мин"
    return f"{minutes} мин"


def compute_category_percentage(category_seconds: int, total_seconds: int) -> int:
    """Compute category percentage of total time."""
    if total_seconds <= 0:
        return 0
    return round(category_seconds * 100 / total_seconds)
