"""Base class for modal form dialogs."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

_FIELD_HEIGHT = 38


class FormDialog(QDialog):
    """Modal dialog with a form, an error line and Save/Cancel buttons.

    Subclasses add rows to ``self._form``, implement ``_check()`` (raise
    ``ValueError`` with a user-facing message) and call ``_add_buttons()`` last.
    An invalid form stays open with the message shown, so nothing typed is lost.
    """

    def __init__(
        self,
        title: str,
        min_width: int,
        parent: QWidget | None = None,
        *,
        accept_text: str = "Сохранить",
    ) -> None:
        super().__init__(parent)

        self._accept_text = accept_text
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

        self._error_label = QLabel()
        self._error_label.setObjectName("formError")
        self._error_label.setWordWrap(True)
        self._error_label.hide()
        self._layout.addWidget(self._error_label)

    def accept(self) -> None:
        """Close the dialog only if the form passes ``_check()``."""
        try:
            self._check()
        except ValueError as error:
            self._error_label.setText(str(error))
            self._error_label.show()
            return
        super().accept()

    def _check(self) -> None:
        """Validate the form; raise ``ValueError`` to keep the dialog open."""

    @staticmethod
    def _fit_field(widget: QWidget) -> None:
        """Give an input the common minimum height."""
        widget.setMinimumHeight(_FIELD_HEIGHT)

    def _add_buttons(self, extra_button: QPushButton | None = None) -> None:
        """Append the button box; ``extra_button`` is shown on the left."""
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.setCenterButtons(False)

        save_button = buttons.button(QDialogButtonBox.StandardButton.Save)
        save_button.setText(self._accept_text)
        save_button.setProperty("primary", True)

        cancel_button = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setText("Отмена")
        cancel_button.setProperty("secondary", True)

        if extra_button is not None:
            buttons.addButton(extra_button, QDialogButtonBox.ButtonRole.DestructiveRole)

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self._layout.addWidget(buttons)
