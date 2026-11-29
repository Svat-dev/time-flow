"""Category business logic service."""

from __future__ import annotations

from models.category import Category
from repositories.category_repository import CategoryRepository
from utils.color import is_valid_hex_color


class CategoryValidationError(ValueError):
    """Category validation error."""


class CategoryService:
    """Service for category management operations."""

    def __init__(self, repository: CategoryRepository) -> None:
        self._repository = repository

    @staticmethod
    def _validate(name: str, color: str) -> None:
        """Validate category data. Raises CategoryValidationError on failure."""
        if not name or not name.strip():
            raise CategoryValidationError("Название категории не может быть пустым")
        if len(name.strip()) > 100:
            raise CategoryValidationError("Название не должно превышать 100 символов")
        if not is_valid_hex_color(color):
            raise CategoryValidationError("Цвет должен быть в формате HEX (#ffffff)")

    def list_categories(self, *, include_archived: bool = False) -> list[Category]:
        """Get all categories."""
        return self._repository.get_all(include_archived=include_archived)

    def get_category(self, category_id: int) -> Category | None:
        """Get category by ID."""
        return self._repository.get_by_id(category_id)

    def create(self, name: str, color: str = "#8caaee") -> int:
        """Create a new category and return its ID."""
        self._validate(name, color)
        return self._repository.create(name.strip(), color)

    def update(self, category_id: int, name: str, color: str) -> bool:
        """Update a category. Returns True if updated."""
        self._validate(name, color)
        return self._repository.update(category_id, name.strip(), color)

    def archive(self, category_id: int) -> bool:
        """Archive a category. Returns True if archived."""
        return self._repository.archive(category_id)

    def restore(self, category_id: int) -> bool:
        """Restore an archived category. Returns True if restored."""
        return self._repository.restore(category_id)

    def delete(self, category_id: int) -> bool:
        """Delete a category. Returns True if deleted."""
        return self._repository.delete(category_id)

    def count_active(self) -> int:
        """Count active (non-archived) categories."""
        return self._repository.count_active()
