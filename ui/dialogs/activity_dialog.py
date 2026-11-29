from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from PySide6.QtCore import QDateTime
from PySide6.QtWidgets import QComboBox, QDateTimeEdit, QLineEdit, QTextEdit

from models.activity import Activity
from models.category import Category
from ui.dialogs.form_dialog import FormDialog

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

_DISPLAY_FORMAT_ = "yyyy-MM-dd HH:mm:ss"
_ISO_FORMAT_ = "yyyy-MM-ddTHH:mm:ss"
_DESCRIPTION_MAX_HEIGHT_ = 100


class ActivityDialog(FormDialog):
    """Dialog for creating or editing an activity/time entry."""

    def __init__(
        self,
        categories: list[Category],
        parent: QWidget | None = None,
        entry: Activity | None = None,
    ) -> None:
        super().__init__("Редактировать запись" if entry else "Добавить запись", 440, parent)

        self._title_edit = QLineEdit(entry.title if entry else "")
        self._title_edit.setPlaceholderText("Название активности")
        self._fit_field(self._title_edit)
        self._form.addRow("Название", self._title_edit)

        self._category_combo = QComboBox()
        self._fit_field(self._category_combo)
        for category in categories:
            self._category_combo.addItem(category.name, category.id)
        if entry:
            index = self._category_combo.findData(entry.category_id)
            if index >= 0:
                self._category_combo.setCurrentIndex(index)
        self._form.addRow("Категория", self._category_combo)

        if entry:
            start = _to_qdatetime_(entry.started_at)
            end = _to_qdatetime_(entry.ended_at) if entry.ended_at else None
        else:
            start = _to_qdatetime_(datetime.now() - timedelta(hours=1))
            end = None

        self._start_edit = self._create_datetime_edit_(start)
        self._form.addRow("Начало", self._start_edit)

        self._end_edit = self._create_datetime_edit_(end or QDateTime.currentDateTime())
        self._form.addRow("Окончание", self._end_edit)

        self._description_edit = QTextEdit((entry.description or "") if entry else "")
        self._description_edit.setPlaceholderText("Описание (необязательно)")
        self._description_edit.setMaximumHeight(_DESCRIPTION_MAX_HEIGHT_)
        self._form.addRow("Описание", self._description_edit)

        self._add_buttons()
        self._title_edit.setFocus()

    def values(self) -> tuple[int, str, str | None, datetime, datetime]:
        """Return dialog values as tuple for service consumption."""
        return (
            self._category_combo.currentData(),
            self._title_edit.text(),
            self._description_edit.toPlainText().strip() or None,
            _to_datetime_(self._start_edit),
            _to_datetime_(self._end_edit),
        )

    def _create_datetime_edit_(self, value: QDateTime) -> QDateTimeEdit:
        edit = QDateTimeEdit()
        edit.setCalendarPopup(True)
        edit.setDisplayFormat(_DISPLAY_FORMAT_)
        self._fit_field(edit)
        edit.setDateTime(value)
        return edit


def _to_qdatetime_(value: datetime) -> QDateTime:
    return QDateTime.fromSecsSinceEpoch(int(value.timestamp()))


def _to_datetime_(edit: QDateTimeEdit) -> datetime:
    return datetime.fromisoformat(edit.dateTime().toString(_ISO_FORMAT_))
