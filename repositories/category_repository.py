"""Category data access layer."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import TYPE_CHECKING

from models.category import Category

if TYPE_CHECKING:
    from app.database import Database


class CategoryRepository:
    """Repository for category persistence operations."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def get_all(self, *, include_archived: bool = False) -> list[Category]:
        """Get all categories, optionally including archived ones."""
        query = "SELECT * FROM categories"
        if not include_archived:
            query += " WHERE is_archived = 0"
        query += " ORDER BY name COLLATE NOCASE"

        rows = self._db.fetch_all(query)
        return [_row_to_category(row) for row in rows]

    def get_by_id(self, category_id: int) -> Category | None:
        """Get category by ID."""
        query = "SELECT * FROM categories WHERE id = ?"
        row = self._db.fetch_one(query, (category_id,))
        return _row_to_category(row) if row else None

    def get_by_name(self, name: str) -> Category | None:
        """Get category by name (case-insensitive)."""
        query = "SELECT * FROM categories WHERE name = ? COLLATE NOCASE"
        row = self._db.fetch_one(query, (name,))
        return _row_to_category(row) if row else None

    def create(self, name: str, color: str) -> int:
        """Create a new category and return its ID."""
        query = "INSERT INTO categories (name, color) VALUES (?, ?)"
        cur = self._db.execute(query, (name, color))
        self._db.commit()
        if cur.lastrowid is None:
            raise RuntimeError("Failed to create category")
        return cur.lastrowid

    def update(self, category_id: int, name: str, color: str) -> bool:
        """Update category. Returns True if row was affected."""
        query = "UPDATE categories SET name = ?, color = ? WHERE id = ?"
        cur = self._db.execute(query, (name, color, category_id))
        self._db.commit()
        return cur.rowcount > 0

    def archive(self, category_id: int) -> bool:
        """Archive a category. Returns True if row was affected."""
        query = "UPDATE categories SET is_archived = 1 WHERE id = ?"
        cur = self._db.execute(query, (category_id,))
        self._db.commit()
        return cur.rowcount > 0

    def restore(self, category_id: int) -> bool:
        """Restore an archived category. Returns True if row was affected."""
        query = "UPDATE categories SET is_archived = 0 WHERE id = ?"
        cur = self._db.execute(query, (category_id,))
        self._db.commit()
        return cur.rowcount > 0

    def delete(self, category_id: int) -> bool:
        """Delete a category (only if no time entries reference it). Returns True if deleted."""
        query = "DELETE FROM categories WHERE id = ?"
        cur = self._db.execute(query, (category_id,))
        self._db.commit()
        return cur.rowcount > 0

    def count_active(self) -> int:
        """Count non-archived categories."""
        row = self._db.fetch_one(
            "SELECT COUNT(*) as cnt FROM categories WHERE is_archived = 0"
        )
        return row["cnt"] if row else 0


def _row_to_category(row: sqlite3.Row) -> Category:
    """Convert database row to Category model."""
    return Category(
        id=row["id"],
        name=row["name"],
        color=row["color"],
        created_at=_parse_datetime(row["created_at"]),
        is_archived=bool(row["is_archived"]),
    )


def _parse_datetime(value: str | None) -> datetime:
    """Parse ISO format datetime string."""
    if value is None:
        return datetime.now()
    return datetime.fromisoformat(value)
