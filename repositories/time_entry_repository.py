"""Time entry data access layer."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import TYPE_CHECKING

from models.activity import Activity

if TYPE_CHECKING:
    from app.database import Database


class TimeEntryRepository:
    """Repository for time entry persistence operations."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def get_active(self) -> Activity | None:
        """Get the currently active (not ended) time entry."""
        query = """
            SELECT e.*, c.name AS category_name, c.color AS category_color
            FROM time_entries e
            JOIN categories c ON c.id = e.category_id
            WHERE e.ended_at IS NULL
            LIMIT 1
        """
        row = self._db.fetch_one(query)
        return _row_to_activity(row) if row else None

    def get_by_id(self, entry_id: int) -> Activity | None:
        """Get time entry by ID with category info."""
        query = """
            SELECT e.*, c.name AS category_name, c.color AS category_color
            FROM time_entries e
            JOIN categories c ON c.id = e.category_id
            WHERE e.id = ?
        """
        row = self._db.fetch_one(query, (entry_id,))
        return _row_to_activity(row) if row else None

    def get_for_day(self, day: date) -> list[Activity]:
        """Get all time entries that overlap with the given day."""
        start_str = f"{day} 00:00:00"
        end_str = f"{day} 23:59:59.999999"

        query = """
            SELECT e.*, c.name AS category_name, c.color AS category_color
            FROM time_entries e
            JOIN categories c ON c.id = e.category_id
            WHERE e.started_at <= ? AND COALESCE(e.ended_at, datetime('now', 'localtime')) >= ?
            ORDER BY e.started_at
        """
        rows = self._db.fetch_all(query, (end_str, start_str))
        return [_row_to_activity(row) for row in rows]

    def get_all_between(
        self, start: date | datetime, end: date | datetime
    ) -> list[Activity]:
        """Get all time entries overlapping with the date range."""
        if isinstance(start, datetime):
            start_str = start.strftime("%Y-%m-%d %H:%M:%S")
        else:
            start_str = f"{start} 00:00:00"

        if isinstance(end, datetime):
            end_str = end.strftime("%Y-%m-%d %H:%M:%S")
        else:
            end_str = f"{end} 23:59:59.999999"

        query = """
            SELECT e.*, c.name AS category_name, c.color AS category_color
            FROM time_entries e
            JOIN categories c ON c.id = e.category_id
            WHERE e.started_at < ? AND COALESCE(e.ended_at, ?) > ?
            ORDER BY e.started_at
        """
        rows = self._db.fetch_all(query, (end_str, end_str, start_str))
        return [_row_to_activity(row) for row in rows]

    def get_for_category_in_range(
        self, category_id: int, start: date, end: date
    ) -> list[Activity]:
        """Get time entries for a specific category within a date range."""
        start_str = f"{start} 00:00:00"
        end_str = f"{end} 23:59:59.999999"

        query = """
            SELECT e.*, c.name AS category_name, c.color AS category_color
            FROM time_entries e
            JOIN categories c ON c.id = e.category_id
            WHERE e.category_id = ?
              AND e.started_at <= ? AND COALESCE(e.ended_at, datetime('now', 'localtime')) >= ?
            ORDER BY e.started_at
        """
        rows = self._db.fetch_all(query, (category_id, end_str, start_str))
        return [_row_to_activity(row) for row in rows]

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
            started_at.strftime("%Y-%m-%d %H:%M:%S"),
            ended_at.strftime("%Y-%m-%d %H:%M:%S") if ended_at else None,
            source,
        )
        cur = self._db.execute(query, params)
        self._db.commit()
        if cur.lastrowid is None:
            raise RuntimeError("Failed to create time entry")
        return cur.lastrowid

    def finish(self, entry_id: int, ended_at: datetime) -> bool:
        """Mark an active time entry as finished. Returns True if updated."""
        query = "UPDATE time_entries SET ended_at = ? WHERE id = ? AND ended_at IS NULL"
        cur = self._db.execute(
            query, (ended_at.strftime("%Y-%m-%d %H:%M:%S"), entry_id)
        )
        self._db.commit()
        return cur.rowcount > 0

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
            started_at.strftime("%Y-%m-%d %H:%M:%S"),
            ended_at.strftime("%Y-%m-%d %H:%M:%S"),
            entry_id,
        )
        cur = self._db.execute(query, params)
        self._db.commit()
        return cur.rowcount > 0

    def delete(self, entry_id: int) -> bool:
        """Delete a time entry. Returns True if deleted."""
        query = "DELETE FROM time_entries WHERE id = ?"
        cur = self._db.execute(query, (entry_id,))
        self._db.commit()
        return cur.rowcount > 0

    def count_for_day(self, day: date) -> int:
        """Count time entries for a day."""
        start_str = f"{day} 00:00:00"
        end_str = f"{day} 23:59:59.999999"
        query = """
            SELECT COUNT(*) as cnt
            FROM time_entries
            WHERE started_at <= ? AND COALESCE(ended_at, datetime('now', 'localtime')) >= ?
        """
        row = self._db.fetch_one(query, (end_str, start_str))
        return row["cnt"] if row else 0


def _row_to_activity(row: sqlite3.Row) -> Activity:
    """Convert database row to Activity model."""
    return Activity(
        id=row["id"],
        category_id=row["category_id"],
        category_name=row["category_name"],
        category_color=row["category_color"],
        title=row["title"],
        description=row["description"],
        started_at=_parse_datetime(row["started_at"]),
        ended_at=_parse_datetime(row["ended_at"]) if row["ended_at"] else None,
        source=row["source"],
        created_at=_parse_datetime(row["created_at"]),
        updated_at=_parse_datetime(row["updated_at"]),
    )


def _parse_datetime(value: str | None) -> datetime:
    """Parse ISO format datetime string."""
    if value is None:
        return datetime.now()
    return datetime.fromisoformat(value)
