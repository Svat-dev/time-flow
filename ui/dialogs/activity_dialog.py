"""Activity dialog for creating/editing time entries."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from PySide6.QtCore import QDateTime
from PySide6.QtWidgets import QComboBox, QDateTimeEdit, QLineEdit, QPushButton, QTextEdit

from models.activity import Activity
from models.category import Category
from ui.dialogs.form_dialog import FormDialog

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget

_DISPLAY_FORMAT = "yyyy-MM-dd HH:mm:ss"
_ISO_FORMAT = "yyyy-MM-ddTHH:mm:ss"
_DESCRIPTION_MAX_HEIGHT = 100

# Результат exec(), если пользователь нажал «Удалить».
DELETE_RESULT = 2


class ActivityDialog(FormDialog):
    """Dialog for creating or editing an activity/time entry.

    ``validator(title, description, start, end)`` raises ``ValueError`` for
    invalid input (the service's own check). When editing, an extra «Удалить»
    button closes the dialog with ``DELETE_RESULT``; «Отмена» only cancels.
    """

    def __init__(
        self,
        categories: list[Category],
        parent: QWidget | None = None,
        entry: Activity | None = None,
        validator: Callable[[str, str | None, datetime, datetime], None] | None = None,
    ) -> None:
        super().__init__("Редактировать запись" if entry else "Добавить запись", 440, parent)

        self._validator = validator

        self._title_edit = QLineEdit(entry.title if entry else "")
        self._title_edit.setPlaceholderText("Название активности")
        self._fit_field(self._title_edit)
        self._form.addRow("Название", self._title_edit)

        self._category_combo = QComboBox()
        self._fit_field(self._category_combo)
        for category in categories:
            label = f"{category.name} (в архиве)" if category.is_archived else category.name
            self._category_combo.addItem(label, category.id)
        if entry:
            # Категория записи всегда есть в списке (даже архивная), иначе при
            # сохранении запись молча переехала бы в первую категорию.
            index = self._category_combo.findData(entry.category_id)
            if index >= 0:
                self._category_combo.setCurrentIndex(index)
        self._form.addRow("Категория", self._category_combo)

        if entry:
            start = _to_qdatetime(entry.started_at)
            end = _to_qdatetime(entry.ended_at) if entry.ended_at else None
        else:
            start = _to_qdatetime(datetime.now() - timedelta(hours=1))
            end = None

        self._start_edit = self._create_datetime_edit(start)
        self._form.addRow("Начало", self._start_edit)

        self._end_edit = self._create_datetime_edit(end or QDateTime.currentDateTime())
        self._form.addRow("Окончание", self._end_edit)

        self._description_edit = QTextEdit((entry.description or "") if entry else "")
        self._description_edit.setPlaceholderText("Описание (необязательно)")
        self._description_edit.setMaximumHeight(_DESCRIPTION_MAX_HEIGHT)
        self._form.addRow("Описание", self._description_edit)

        delete_button = None
        if entry:
            delete_button = QPushButton("Удалить")
            delete_button.setProperty("danger", True)
            delete_button.clicked.connect(lambda: self.done(DELETE_RESULT))

        self._add_buttons(delete_button)
        self._title_edit.setFocus()

    def values(self) -> tuple[int, str, str | None, datetime, datetime]:
        """Return dialog values as tuple for service consumption."""
        return (
            self._category_combo.currentData(),
            self._title_edit.text(),
            self._description_edit.toPlainText().strip() or None,
            _to_datetime(self._start_edit),
            _to_datetime(self._end_edit),
        )

    def _check(self) -> None:
        if self._validator is not None:
            _, title, description, start, end = self.values()
            self._validator(title, description, start, end)

    def _create_datetime_edit(self, value: QDateTime) -> QDateTimeEdit:
        edit = QDateTimeEdit()
        edit.setCalendarPopup(True)
        edit.setDisplayFormat(_DISPLAY_FORMAT)
        self._fit_field(edit)
        edit.setDateTime(value)
        return edit


def _to_qdatetime(value: datetime) -> QDateTime:
    return QDateTime.fromSecsSinceEpoch(int(value.timestamp()))


def _to_datetime(edit: QDateTimeEdit) -> datetime:
    return datetime.fromisoformat(edit.dateTime().toString(_ISO_FORMAT))
