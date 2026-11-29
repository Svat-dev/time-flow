"""Category domain model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Category:
    """Category entity."""

    id: int
    name: str
    color: str
    created_at: datetime
    is_archived: bool

    @property
    def is_active(self) -> bool:
        return not self.is_archived
