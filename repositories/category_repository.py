"""Category data access layer."""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

from models.category import Category
from utils.dates import parse_datetime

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

        return [_row_to_category(row) for row in self._db.fetch_all(query)]

    def get_by_id(self, category_id: int) -> Category | None:
        """Get category by ID."""
        row = self._db.fetch_one("SELECT * FROM categories WHERE id = ?", (category_id,))
        return _row_to_category(row) if row else None

    def get_by_name(self, name: str) -> Category | None:
        """Get category by name (case-insensitive)."""
        row = self._db.fetch_one("SELECT * FROM categories WHERE name = ? COLLATE NOCASE", (name,))
        return _row_to_category(row) if row else None

    def create(self, name: str, color: str) -> int:
        """Create a new category and return its ID."""
        cursor = self._db.execute(
            "INSERT INTO categories (name, color) VALUES (?, ?)", (name, color)
        )
        self._db.commit()
        if cursor.lastrowid is None:
            raise RuntimeError("Failed to create category")
        return cursor.lastrowid

    def update(self, category_id: int, name: str, color: str) -> bool:
        """Update category. Returns True if row was affected."""
        return self._write(
            "UPDATE categories SET name = ?, color = ? WHERE id = ?",
            (name, color, category_id),
        )

    def archive(self, category_id: int) -> bool:
        """Archive a category. Returns True if row was affected."""
        return self._write("UPDATE categories SET is_archived = 1 WHERE id = ?", (category_id,))

    def restore(self, category_id: int) -> bool:
        """Restore an archived category. Returns True if row was affected."""
        return self._write("UPDATE categories SET is_archived = 0 WHERE id = ?", (category_id,))

    def delete(self, category_id: int) -> bool:
        """Delete a category (only if no time entries reference it)."""
        return self._write("DELETE FROM categories WHERE id = ?", (category_id,))

    def count_active(self) -> int:
        """Count non-archived categories."""
        row = self._db.fetch_one("SELECT COUNT(*) AS cnt FROM categories WHERE is_archived = 0")
        return row["cnt"] if row else 0

    def _write(self, query: str, params: tuple[object, ...]) -> bool:
        """Execute a write query. Returns True if any row was affected."""
        cursor = self._db.execute(query, params)
        self._db.commit()
        return cursor.rowcount > 0


def _row_to_category(row: sqlite3.Row) -> Category:
    """Convert database row to Category model."""
    return Category(
        id=row["id"],
        name=row["name"],
        color=row["color"],
        created_at=parse_datetime(row["created_at"]),
        is_archived=bool(row["is_archived"]),
    )
