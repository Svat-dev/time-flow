"""Dialog for jumping to a day with a calendar."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QCalendarWidget

from ui.dialogs.form_dialog import FormDialog

if TYPE_CHECKING:
    from PySide6.QtWidgets import QWidget


class DateDialog(FormDialog):
    """Calendar dialog; future days are not selectable (nothing can be tracked there)."""

    def __init__(self, current: date, parent: QWidget | None = None) -> None:
        super().__init__("Выбор дня", 360, parent, accept_text="Перейти")

        self._calendar = QCalendarWidget()
        self._calendar.setGridVisible(False)
        self._calendar.setMaximumDate(QDate.currentDate())
        self._calendar.setSelectedDate(QDate(current.year, current.month, current.day))
        self._layout.addWidget(self._calendar)

        self._add_buttons()

    def selected_day(self) -> date:
        """Return the day chosen in the calendar."""
        picked = self._calendar.selectedDate()
        return date(picked.year(), picked.month(), picked.day())
