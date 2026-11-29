"""Category dialog for creating/editing categories."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QColorDialog, QLineEdit, QPushButton

from models.category import Category
from ui.dialogs.form_dialog import FormDialog
from utils.color import random_hex_color

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

_TEXT_ON_LIGHT = "#232634"
_TEXT_ON_DARK = "#c6d0f5"
_LIGHTNESS_THRESHOLD = 140


class CategoryDialog(FormDialog):
    """Dialog for creating or editing a category.

    ``validator(name, color)`` raises ``ValueError`` for invalid input; it is the
    service's own check, so the dialog and the service never disagree.
    """

    def __init__(
        self,
        parent: QWidget | None = None,
        category: Category | None = None,
        validator: Callable[[str, str], None] | None = None,
    ) -> None:
        super().__init__("Изменить категорию" if category else "Новая категория", 400, parent)

        self._validator = validator
        self._color = category.color if category else random_hex_color()

        self._name_edit = QLineEdit(category.name if category else "")
        self._name_edit.setPlaceholderText("Название категории")
        self._fit_field(self._name_edit)
        self._form.addRow("Название", self._name_edit)

        self._color_button = QPushButton(self._color)
        self._fit_field(self._color_button)
        self._color_button.setMinimumWidth(120)
        self._color_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._color_button.setProperty("colorButton", True)
        self._update_color_button()
        self._color_button.clicked.connect(self._pick_color)
        self._form.addRow("Цвет", self._color_button)

        self._add_buttons()
        self._name_edit.setFocus()

    def values(self) -> tuple[str, str]:
        """Return dialog values as tuple for service consumption."""
        return self._name_edit.text(), self._color

    def _check(self) -> None:
        if self._validator is not None:
            self._validator(*self.values())

    def _pick_color(self) -> None:
        color = QColorDialog.getColor(QColor(self._color), self, "Выберите цвет")
        if color.isValid():
            self._color = color.name()
            self._update_color_button()

    def _update_color_button(self) -> None:
        # Фон зависит от выбранного цвета, остальное оформление — в app.qss.
        is_light = QColor(self._color).lightness() > _LIGHTNESS_THRESHOLD
        text_color = _TEXT_ON_LIGHT if is_light else _TEXT_ON_DARK
        self._color_button.setText(self._color)
        self._color_button.setStyleSheet(f"background-color: {self._color}; color: {text_color};")
