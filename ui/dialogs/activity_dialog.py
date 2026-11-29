"""Activity dialog for creating/editing time entries."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from PySide6.QtCore import QDateTime, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDateTimeEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QVBoxLayout,
)

from models.activity import Activity
from models.category import Category

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

Q_DATETIME_FORMAT = "yyyy-MM-dd HH:mm:ss"
ISO_FORMAT = "yyyy-MM-ddTHH:mm:ss"


class ActivityDialog(QDialog):
    """Dialog for creating or editing an activity/time entry."""

    def __init__(
        self,
        categories: list[Category],
        parent: QWidget | None = None,
        entry: Activity | None = None,
    ) -> None:
        super().__init__(parent)

        self.setWindowTitle("Редактировать запись" if entry else "Добавить запись")
        self.setMinimumWidth(440)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(14)

        self._title_edit = QLineEdit(entry.title if entry else "")
        self._title_edit.setPlaceholderText("Название активности")
        self._title_edit.setMinimumHeight(38)
        form.addRow("Название", self._title_edit)

        self._category_combo = QComboBox()
        self._category_combo.setMinimumHeight(38)
        for cat in categories:
            self._category_combo.addItem(cat.name, cat.id)
        form.addRow("Категория", self._category_combo)

        self._start_edit = QDateTimeEdit()
        self._start_edit.setCalendarPopup(True)
        self._start_edit.setDisplayFormat(Q_DATETIME_FORMAT)
        self._start_edit.setMinimumHeight(38)

        now = datetime.now()
        if entry:
            start_dt = QDateTime.fromString(
                entry.started_at.isoformat().replace("T", " "), Q_DATETIME_FORMAT
            )
        else:
            start_dt = QDateTime.fromSecsSinceEpoch(
                int((now - timedelta(hours=1)).timestamp())
            )
        self._start_edit.setDateTime(start_dt)
        form.addRow("Начало", self._start_edit)

        self._end_edit = QDateTimeEdit()
        self._end_edit.setCalendarPopup(True)
        self._end_edit.setDisplayFormat(Q_DATETIME_FORMAT)
        self._end_edit.setMinimumHeight(38)

        if entry and entry.ended_at:
            end_dt = QDateTime.fromString(
                entry.ended_at.isoformat().replace("T", " "), Q_DATETIME_FORMAT
            )
        else:
            end_dt = QDateTime.currentDateTime()
        self._end_edit.setDateTime(end_dt)
        form.addRow("Окончание", self._end_edit)

        self._description_edit = QTextEdit((entry.description or "") if entry else "")
        self._description_edit.setPlaceholderText("Описание (необязательно)")
        self._description_edit.setMaximumHeight(100)
        form.addRow("Описание", self._description_edit)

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

        if entry:
            index = self._category_combo.findData(entry.category_id)
            if index >= 0:
                self._category_combo.setCurrentIndex(index)

        self._title_edit.setFocus()

    def values(self) -> tuple[int, str, str | None, datetime, datetime]:
        """Return dialog values as tuple for service consumption."""
        return (
            self._category_combo.currentData(),
            self._title_edit.text(),
            self._description_edit.toPlainText().strip() or None,
            datetime.fromisoformat(self._start_edit.dateTime().toString(ISO_FORMAT)),
            datetime.fromisoformat(self._end_edit.dateTime().toString(ISO_FORMAT)),
        )
