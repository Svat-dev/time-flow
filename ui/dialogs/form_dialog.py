"""Base class for modal form dialogs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QVBoxLayout

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

_FIELD_HEIGHT_ = 38


class FormDialog(QDialog):
    """Modal dialog with a form and Save/Cancel buttons.

    Subclasses add rows to ``self._form`` and call ``_add_buttons()`` last.
    """

    def __init__(
        self,
        title: str,
        min_width: int,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self.setWindowTitle(title)
        self.setMinimumWidth(min_width)
        self.setModal(True)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(24, 24, 24, 24)
        self._layout.setSpacing(16)

        self._form = QFormLayout()
        self._form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        self._form.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self._form.setHorizontalSpacing(16)
        self._form.setVerticalSpacing(14)
        self._layout.addLayout(self._form)

    @staticmethod
    def _fit_field(widget: QWidget) -> None:
        """Give an input the common minimum height."""
        widget.setMinimumHeight(_FIELD_HEIGHT_)

    def _add_buttons(self) -> None:
        """Append the Save/Cancel button box."""
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.setCenterButtons(False)

        save_button = buttons.button(QDialogButtonBox.StandardButton.Save)
        save_button.setText("Сохранить")
        save_button.setProperty("primary", True)

        cancel_button = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setText("Отмена")
        cancel_button.setProperty("secondary", True)

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self._layout.addWidget(buttons)
