"""Category dialog for creating/editing categories."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from models.category import Category
from utils.color import random_hex_color

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget


class CategoryDialog(QDialog):
    """Dialog for creating or editing a category."""

    def __init__(
        self, parent: QWidget | None = None, category: Category | None = None
    ) -> None:
        super().__init__(parent)

        self.setWindowTitle("Изменить категорию" if category else "Новая категория")
        self.setMinimumWidth(400)
        self.setModal(True)

        self._color = category.color if category else random_hex_color()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(14)

        self._name_edit = QLineEdit(category.name if category else "")
        self._name_edit.setPlaceholderText("Название категории")
        self._name_edit.setMinimumHeight(38)
        form.addRow("Название", self._name_edit)

        self._color_button = QPushButton(self._color)
        self._color_button.setMinimumHeight(38)
        self._color_button.setMinimumWidth(120)
        self._color_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._color_button.setProperty("colorButton", True)
        self._update_color_button_style()
        self._color_button.clicked.connect(self._pick_color)
        form.addRow("Цвет", self._color_button)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.setCenterButtons(False)

        save_btn = buttons.button(QDialogButtonBox.StandardButton.Save)
        if save_btn:
            save_btn.setText("Сохранить")
            save_btn.setProperty("primary", True)

        cancel_btn = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        if cancel_btn:
            cancel_btn.setText("Отмена")
            cancel_btn.setProperty("secondary", True)

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self._name_edit.setFocus()

    def _pick_color(self) -> None:
        color = QColorDialog.getColor(QColor(self._color), self, "Выберите цвет")
        if color.isValid():
            self._color = color.name()
            self._color_button.setText(self._color)
            self._update_color_button_style()

    def _update_color_button_style(self) -> None:
        # Фон зависит от выбранного цвета, остальное оформление — в app.qss.
        text_color = "#232634" if QColor(self._color).lightness() > 140 else "#c6d0f5"
        self._color_button.setStyleSheet(
            f"background-color: {self._color}; color: {text_color};"
        )

    def values(self) -> tuple[str, str]:
        """Return dialog values as tuple for service consumption."""
        return (
            self._name_edit.text(),
            self._color,
        )
