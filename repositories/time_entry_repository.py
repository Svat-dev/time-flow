"""Time entry data access layer."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import TYPE_CHECKING

from models.activity import Activity
from utils.dates import format_datetime, parse_datetime

if TYPE_CHECKING:
    from app.database import Database

_SELECT_ACTIVITY = """
    SELECT e.*, c.name AS category_name, c.color AS category_color
    FROM time_entries e
    JOIN categories c ON c.id = e.category_id
"""

_NOW_SQL = "datetime('now', 'localtime')"


class TimeEntryRepository:
    """Repository for time entry persistence operations."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def get_active(self) -> Activity | None:
        """Get the currently active (not ended) time entry."""
        row = self._db.fetch_one(f"{_SELECT_ACTIVITY} WHERE e.ended_at IS NULL LIMIT 1")
        return _row_to_activity(row) if row else None

    def get_by_id(self, entry_id: int) -> Activity | None:
        """Get time entry by ID with category info."""
        row = self._db.fetch_one(f"{_SELECT_ACTIVITY} WHERE e.id = ?", (entry_id,))
        return _row_to_activity(row) if row else None

    def get_for_day(self, day: date) -> list[Activity]:
        """Get all time entries that overlap with the given day."""
        return self.get_for_range(day, day)

    def get_for_range(self, start: date, end: date) -> list[Activity]:
        """Get all time entries that overlap with the date range (inclusive)."""
        query = f"""
            {_SELECT_ACTIVITY}
            WHERE e.started_at <= ? AND COALESCE(e.ended_at, {_NOW_SQL}) >= ?
            ORDER BY e.started_at
        """
        rows = self._db.fetch_all(query, _overlap_params(start, end))
        return [_row_to_activity(row) for row in rows]

    def get_for_category_in_range(self, category_id: int, start: date, end: date) -> list[Activity]:
        """Get time entries for a specific category within a date range."""
        end_str, start_str = _overlap_params(start, end)
        query = f"""
            {_SELECT_ACTIVITY}
            WHERE e.category_id = ?
              AND e.started_at <= ? AND COALESCE(e.ended_at, {_NOW_SQL}) >= ?
            ORDER BY e.started_at
        """
        rows = self._db.fetch_all(query, (category_id, end_str, start_str))
        return [_row_to_activity(row) for row in rows]

    def find_overlapping(
        self, started_at: datetime, ended_at: datetime, exclude_id: int | None = None
    ) -> Activity | None:
        """Find an entry that overlaps the interval (a running entry lasts until now)."""
        query = f"""
            {_SELECT_ACTIVITY}
            WHERE e.started_at < ? AND COALESCE(e.ended_at, ?) > ? AND e.id != ?
            ORDER BY e.started_at
            LIMIT 1
        """
        params = (
            format_datetime(ended_at),
            format_datetime(datetime.now()),
            format_datetime(started_at),
            exclude_id or 0,
        )
        row = self._db.fetch_one(query, params)
        return _row_to_activity(row) if row else None

    def create(
        self,
        category_id: int,
        title: str,
        description: str | None,
        started_at: datetime,
        ended_at: datetime | None,
        source: str,
    ) -> int:
        """Create a new time entry and return its ID."""
        query = """
            INSERT INTO time_entries (category_id, title, description, started_at, ended_at, source)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            category_id,
            title,
            description,
            format_datetime(started_at),
            format_datetime(ended_at) if ended_at else None,
            source,
        )
        cursor = self._db.execute(query, params)
        self._db.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("Failed to create time entry")
        return cursor.lastrowid

    def finish(self, entry_id: int, ended_at: datetime) -> bool:
        """Mark an active time entry as finished. Returns True if updated."""
        return self._write(
            "UPDATE time_entries SET ended_at = ? WHERE id = ? AND ended_at IS NULL",
            (format_datetime(ended_at), entry_id),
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
        query = """
            UPDATE time_entries
            SET category_id = ?, title = ?, description = ?, started_at = ?, ended_at = ?
            WHERE id = ?
        """
        params = (
            category_id,
            title,
            description,
            format_datetime(started_at),
            format_datetime(ended_at),
            entry_id,
        )
        return self._write(query, params)

    def delete(self, entry_id: int) -> bool:
        """Delete a time entry. Returns True if deleted."""
        return self._write("DELETE FROM time_entries WHERE id = ?", (entry_id,))

    def _write(self, query: str, params: tuple[object, ...]) -> bool:
        """Execute a write query. Returns True if any row was affected."""
        cursor = self._db.execute(query, params)
        self._db.commit()
        return cursor.rowcount > 0


def _overlap_params(start: date, end: date) -> tuple[str, str]:
    """Return (end, start) bound strings in the order the overlap queries expect."""
    return f"{end} 23:59:59.999999", f"{start} 00:00:00"


def _row_to_activity(row: sqlite3.Row) -> Activity:
    """Convert database row to Activity model."""
    ended_at = row["ended_at"]
    return Activity(
        id=row["id"],
        category_id=row["category_id"],
        category_name=row["category_name"],
        category_color=row["category_color"],
        title=row["title"],
        description=row["description"],
        started_at=parse_datetime(row["started_at"]),
        ended_at=parse_datetime(ended_at) if ended_at else None,
        source=row["source"],
        created_at=parse_datetime(row["created_at"]),
        updated_at=parse_datetime(row["updated_at"]),
    )
