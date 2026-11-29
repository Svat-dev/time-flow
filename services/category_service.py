"""Category business logic service."""

from __future__ import annotations

import sqlite3

from models.category import Category
from repositories.category_repository import CategoryRepository
from services.validation import MAX_CATEGORY_NAME_LENGTH
from utils.color import is_valid_hex_color


class CategoryValidationError(ValueError):
    """Category validation error."""


class CategoryService:
    """Service for category management operations."""

    def __init__(self, repository: CategoryRepository) -> None:
        self._repository = repository

    def validate(self, name: str, color: str, *, exclude_id: int | None = None) -> None:
        """Check all rules for a category. Raises CategoryValidationError.

        Uniqueness is checked with ``casefold()``: SQLite's NOCASE ignores case
        only for Latin letters, so «Работа» and «работа» would otherwise differ.
        """
        cleaned = (name or "").strip()
        if not cleaned:
            raise CategoryValidationError("Название категории не может быть пустым")
        if len(cleaned) > MAX_CATEGORY_NAME_LENGTH:
            raise CategoryValidationError(
                f"Название не должно превышать {MAX_CATEGORY_NAME_LENGTH} символов"
            )
        if not is_valid_hex_color(color):
            raise CategoryValidationError("Цвет должен быть в формате #rrggbb")

        folded = cleaned.casefold()
        for category in self._repository.get_all(include_archived=True):
            if category.id != exclude_id and category.name.casefold() == folded:
                raise CategoryValidationError("Категория с таким названием уже существует")

    def list_categories(self, *, include_archived: bool = False) -> list[Category]:
        """Get all categories."""
        return self._repository.get_all(include_archived=include_archived)

    def get_category(self, category_id: int) -> Category | None:
        """Get category by ID."""
        return self._repository.get_by_id(category_id)

    def create(self, name: str, color: str) -> int:
        """Create a new category. Returns category ID."""
        self.validate(name, color)
        try:
            return self._repository.create(name.strip(), color)
        except sqlite3.IntegrityError as error:
            raise CategoryValidationError("Категория с таким названием уже существует") from error

    def update(self, category_id: int, name: str, color: str) -> bool:
        """Update category. Returns True if updated."""
        self.validate(name, color, exclude_id=category_id)
        try:
            return self._repository.update(category_id, name.strip(), color)
        except sqlite3.IntegrityError as error:
            raise CategoryValidationError("Категория с таким названием уже существует") from error

    def archive(self, category_id: int) -> bool:
        """Archive a category. Returns True if archived."""
        return self._repository.archive(category_id)

    def restore(self, category_id: int) -> bool:
        """Restore an archived category. Returns True if restored."""
        return self._repository.restore(category_id)

    def delete(self, category_id: int) -> bool:
        """Delete a category that has no entries. Returns True if deleted."""
        try:
            return self._repository.delete(category_id)
        except sqlite3.IntegrityError as error:
            raise CategoryValidationError(
                "Нельзя удалить категорию, у которой есть записи. Заархивируйте её"
            ) from error

    def count_active(self) -> int:
        """Count non-archived categories."""
        return self._repository.count_active()
