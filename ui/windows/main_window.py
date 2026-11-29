"""Main application window."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta

from PySide6.QtCore import QDate, Qt, QTimer
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QDateEdit,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
)

from app.config import CONFIG
from app.logging_setup import logger
from models.activity import Activity
from models.analytics import DayAnalytics, compute_category_percentage
from services.activity_service import ActivityService
from services.analytics_service import AnalyticsService
from services.category_service import CategoryService
from services.timer_service import TimerService
from ui.dialogs.activity_dialog import DELETE_RESULT, ActivityDialog
from ui.dialogs.category_dialog import CategoryDialog
from ui.dialogs.date_dialog import DateDialog
from ui.widgets.category_row_widget import CategoryRowWidget
from ui.widgets.timeline_widget import TimelineWidget
from ui.windows.ui_main_window import Ui_MainWindow
from utils.dates import format_clock, format_long_date

# Ошибки сервисов (ValueError/RuntimeError) показываем пользователю как есть.
_SERVICE_ERRORS = (ValueError, RuntimeError)

# Периоды для окна «Аналитика»: название -> число дней, оканчивающихся выбранным днём.
_ANALYTICS_PERIODS = {"День": 1, "Неделя (7 дней)": 7, "Месяц (30 дней)": 30}


class MainWindow(QMainWindow):
    """Main application window.

    Данные дня загружаются одним запросом и используются и таймлайном, и
    аналитикой. Таймеры (тик секундомера и фоновое обновление) работают только
    пока идёт запись; в простое приложение ничего не опрашивает.
    """

    def __init__(
        self,
        categories: CategoryService,
        activities: ActivityService,
        timer: TimerService,
        analytics: AnalyticsService,
    ) -> None:
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)  # type: ignore[no-untyped-call]

        self._categories = categories
        self._activities = activities
        self._timer = timer
        self._analytics = analytics

        self._current_day: date = date.today()
        self._active: Activity | None = None
        self._breakdown_key: tuple[object, ...] | None = None

        self._nav_buttons = (
            self.ui.todayButton,
            self.ui.analyticsButton,
            self.ui.historyButton,
            self.ui.settingsButton,
        )
        for button in self._nav_buttons:
            button.setCheckable(True)

        self._timeline = TimelineWidget(self.ui.timelineCard)
        self._start_button = QPushButton("Запустить")
        self._prev_day_button = QPushButton("‹")
        self._next_day_button = QPushButton("›")
        self._date_edit = QDateEdit()
        self._install_widgets()
        self._connect_signals()

        self._tick_timer = QTimer(self)
        self._tick_timer.setInterval(CONFIG.ui.clock_tick_interval_ms)
        self._tick_timer.timeout.connect(self._update_stopwatch)

        self._sync_timer = QTimer(self)
        self._sync_timer.setInterval(CONFIG.ui.refresh_interval_ms)
        self._sync_timer.timeout.connect(self._refresh_day_view)

        self._reload_categories()
        self._sync_day_controls()
        self._refresh_all()

    # ---------------------------------------------------------------- setup

    def _install_widgets(self) -> None:
        """Replace the timeline placeholder; add the start button and day navigation."""
        self._timeline.setObjectName("timelineWidget")
        self.ui.timelineCardLayout.replaceWidget(self.ui.timelinePlaceholder, self._timeline)
        self.ui.timelinePlaceholder.deleteLater()

        self._start_button.setObjectName("startTimerButton")
        self._start_button.setProperty("primary", True)
        self._start_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ui.timerButtonsLayout.insertWidget(0, self._start_button)

        self._prev_day_button.setObjectName("prevDayButton")
        self._prev_day_button.setToolTip("Предыдущий день")
        self._next_day_button.setObjectName("nextDayButton")
        self._next_day_button.setToolTip("Следующий день")
        for button in (self._prev_day_button, self._next_day_button):
            button.setCursor(Qt.CursorShape.PointingHandCursor)

        self._date_edit.setObjectName("dateEdit")
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDisplayFormat("dd.MM.yyyy")

        day_navigation = QHBoxLayout()
        day_navigation.setSpacing(4)
        day_navigation.addWidget(self._prev_day_button)
        day_navigation.addWidget(self._date_edit)
        day_navigation.addWidget(self._next_day_button)
        index = self.ui.headerLayout.indexOf(self.ui.addEntryButton)
        self.ui.headerLayout.insertLayout(index, day_navigation)

    def _connect_signals(self) -> None:
        self.ui.addEntryButton.clicked.connect(self._add_activity)
        self.ui.todayButton.clicked.connect(self._go_today)
        self.ui.analyticsButton.clicked.connect(self._show_analytics)
        self.ui.historyButton.clicked.connect(self._show_history)
        self.ui.settingsButton.clicked.connect(self._manage_categories)
        self.ui.categoryFilter.currentIndexChanged.connect(self._on_filter_changed)
        self.ui.stopTimerButton.clicked.connect(self._stop_timer)
        self.ui.switchTimerButton.clicked.connect(self._switch_timer)
        self._start_button.clicked.connect(self._start_timer)
        self._prev_day_button.clicked.connect(lambda: self._shift_day(-1))
        self._next_day_button.clicked.connect(lambda: self._shift_day(1))
        self._date_edit.dateChanged.connect(self._on_date_picked)
        self._timeline.entry_selected.connect(self._edit_activity)

    @contextmanager
    def _reporting_errors(self) -> Iterator[None]:
        """Show expected errors in a message box instead of crashing.

        Service errors carry a ready message. Database errors are logged and shown
        in general words, so raw SQLite text never reaches the user.
        """
        try:
            yield
        except _SERVICE_ERRORS as error:
            QMessageBox.warning(self, "Ошибка", str(error))
        except sqlite3.Error:
            logger.exception("Database error")
            QMessageBox.warning(
                self, "Ошибка базы данных", "Не удалось выполнить операцию. Подробности в журнале."
            )

    # ---------------------------------------------------------------- days

    def _set_day(self, day: date) -> None:
        """Show another day."""
        self._current_day = day
        self._sync_day_controls()
        self._refresh_all()

    def _sync_day_controls(self) -> None:
        """Reflect the current day in the date edit and the navigation buttons."""
        today = date.today()
        self._date_edit.blockSignals(True)
        try:
            self._date_edit.setMaximumDate(QDate(today.year, today.month, today.day))
            self._date_edit.setDate(
                QDate(self._current_day.year, self._current_day.month, self._current_day.day)
            )
        finally:
            self._date_edit.blockSignals(False)
        self._next_day_button.setEnabled(self._current_day < today)

    def _shift_day(self, delta: int) -> None:
        self._set_day(min(date.today(), self._current_day + timedelta(days=delta)))

    def _on_date_picked(self, picked: QDate) -> None:
        self._set_day(date(picked.year(), picked.month(), picked.day()))

    def _go_today(self) -> None:
        self._set_day(date.today())

    # -------------------------------------------------------------- refresh

    def _refresh_all(self) -> None:
        """Reload the active timer and everything shown for the current day."""
        self._active = self._timer.current()
        self._update_date_label()
        self._refresh_day_view()
        self._refresh_timer_card()

    def _reload_categories(self) -> None:
        """Rebuild the category filter (only needed when categories change)."""
        combo = self.ui.categoryFilter
        selected_id = combo.currentData()

        combo.blockSignals(True)
        try:
            combo.clear()
            combo.addItem("Все категории", None)
            for category in self._categories.list_categories():
                combo.addItem(category.name, category.id)
            combo.setCurrentIndex(max(0, combo.findData(selected_id)))
        finally:
            combo.blockSignals(False)

    def _refresh_day_view(self) -> None:
        """Load the day's entries once and update timeline and analytics."""
        entries = self._activities.list_for_day(self._current_day)
        self._timeline.set_entries(
            entries, self._current_day, self.ui.categoryFilter.currentData()
        )
        self._show_stats(self._analytics.summarize_day(entries, self._current_day))

    def _update_date_label(self) -> None:
        day = self._current_day
        is_today = day == date.today()
        self.ui.pageTitle.setText("Сегодня" if is_today else day.strftime("%d.%m.%Y"))
        self.ui.dateLabel.setText(format_long_date(day))

    def _show_stats(self, stats: DayAnalytics) -> None:
        is_today = self._current_day == date.today()

        self.ui.trackedValue.setText(stats.formatted_total)
        self.ui.trackedHint.setText("Учтённое время")

        self.ui.activitiesValue.setText(str(stats.activity_count))
        self.ui.activitiesHint.setText(
            "За текущий день" if is_today else f"За {self._current_day.strftime('%d.%m.%Y')}"
        )

        top = stats.top_category
        if top:
            percent = compute_category_percentage(top.seconds, stats.total_seconds)
            self.ui.topCategoryValue.setText(top.name)
            self.ui.topCategoryHint.setText(f"{top.formatted_duration} · {percent}%")
        else:
            self.ui.topCategoryValue.setText("—")
            self.ui.topCategoryHint.setText("Пока нет данных")

        self._show_category_breakdown(stats)

    def _show_category_breakdown(self, stats: DayAnalytics) -> None:
        """Rebuild the breakdown rows, but only if what they display has changed."""
        key = tuple(
            (
                category.category_id,
                category.name,
                category.color,
                category.formatted_duration,
                compute_category_percentage(category.seconds, stats.total_seconds),
            )
            for category in stats.categories
        )
        if key == self._breakdown_key:
            return
        self._breakdown_key = key

        layout = self.ui.categoriesContentLayout
        while (item := layout.takeAt(0)) is not None:
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not stats.categories:
            empty_label = QLabel("Нет данных за этот день")
            empty_label.setObjectName("emptyLabel")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(empty_label)
            return

        for category in stats.categories:
            layout.addWidget(
                CategoryRowWidget(
                    category_name=category.name,
                    category_color=category.color,
                    duration_seconds=category.seconds,
                    total_seconds=stats.total_seconds,
                    parent=self.ui.categoriesContent,
                )
            )

    def _refresh_timer_card(self) -> None:
        active = self._active
        is_running = active is not None

        self.ui.stopTimerButton.setEnabled(is_running)
        self.ui.switchTimerButton.setEnabled(is_running)
        self._start_button.setVisible(not is_running)

        if active is None:
            self._tick_timer.stop()
            self._sync_timer.stop()
            self.ui.timerActivityName.setText("Нет активной активности")
            self.ui.timerCategory.setText("")
            self.ui.timerCategory.setStyleSheet("")
            self.ui.timerValue.setText(format_clock(0))
            return

        self.ui.timerActivityName.setText(active.title)
        self.ui.timerCategory.setText(f"●  {active.category_name}")
        self.ui.timerCategory.setStyleSheet(f"color: {active.category_color};")
        self._update_stopwatch()
        self._tick_timer.start()
        self._sync_timer.start()

    def _update_stopwatch(self) -> None:
        """Tick the stopwatch from the cached active entry (no DB access)."""
        if self._active is not None:
            self.ui.timerValue.setText(format_clock(self._active.duration_seconds))

    def _on_filter_changed(self) -> None:
        self._timeline.set_category_filter(self.ui.categoryFilter.currentData())

    # -------------------------------------------------------------- actions

    def _manage_categories(self) -> None:
        """Show the category management menu."""
        button = self.ui.settingsButton
        categories = self._categories.list_categories(include_archived=True)

        menu = QMenu(self)
        menu.setObjectName("categoryMenu")
        add_action = menu.addAction("Добавить категорию")
        menu.addSeparator()

        edit_actions = {
            menu.addAction(f"Изменить: {category.name}"): category
            for category in categories
            if category.is_active
        }
        menu.addSeparator()

        archive_actions = {
            menu.addAction(f"Архивировать: {category.name}"): category
            for category in categories
            if category.is_active
        }
        archive_actions.update(
            {
                menu.addAction(f"Восстановить: {category.name}"): category
                for category in categories
                if category.is_archived
            }
        )

        chosen = menu.exec(button.mapToGlobal(button.rect().bottomLeft()))
        if chosen is None:
            return

        with self._reporting_errors():
            if chosen == add_action:
                dialog = CategoryDialog(self, validator=self._categories.validate)
                if dialog.exec():
                    self._categories.create(*dialog.values())
            elif chosen in edit_actions:
                category = edit_actions[chosen]
                dialog = CategoryDialog(
                    self,
                    category,
                    validator=lambda name, color: self._categories.validate(
                        name, color, exclude_id=category.id
                    ),
                )
                if dialog.exec():
                    self._categories.update(category.id, *dialog.values())
            elif chosen in archive_actions:
                category = archive_actions[chosen]
                if category.is_archived:
                    self._categories.restore(category.id)
                else:
                    self._categories.archive(category.id)

        self._reload_categories()
        self._refresh_all()

    def _ensure_categories(self) -> bool:
        """Return True if a category exists; otherwise offer to create one."""
        if self._categories.list_categories():
            return True
        QMessageBox.information(self, "Категории", "Сначала создайте категорию.")
        self._manage_categories()
        return False

    def _add_activity(self) -> None:
        """Add a new manual activity."""
        if not self._ensure_categories():
            return

        dialog = ActivityDialog(
            self._categories.list_categories(), self, validator=self._activities.validate
        )
        if not dialog.exec():
            return

        with self._reporting_errors():
            self._activities.create_manual(*dialog.values())
            self._refresh_all()

    def _edit_activity(self, entry_id: int) -> None:
        """Edit or delete an existing activity."""
        entry = self._activities.get_by_id(entry_id)
        if entry is None:
            QMessageBox.warning(self, "Ошибка", f"Запись с id={entry_id} не найдена")
            return
        if entry.is_active:
            return

        # Категория записи должна быть в списке, даже если её уже заархивировали.
        categories = [
            category
            for category in self._categories.list_categories(include_archived=True)
            if category.is_active or category.id == entry.category_id
        ]
        dialog = ActivityDialog(
            categories,
            self,
            entry,
            validator=lambda title, description, start, end: self._activities.validate(
                title, description, start, end, exclude_id=entry_id
            ),
        )

        result = dialog.exec()
        if result == DELETE_RESULT:
            self._confirm_delete(entry)
        elif result:
            with self._reporting_errors():
                self._activities.update(entry_id, *dialog.values())
                self._refresh_all()

    def _confirm_delete(self, entry: Activity) -> None:
        answer = QMessageBox.question(
            self,
            "Удалить запись?",
            f"Удалить «{entry.title}»? Это действие нельзя отменить.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            with self._reporting_errors():
                self._activities.delete(entry.id)
                self._refresh_all()

    def _start_timer(self) -> None:
        self._prompt_and_start(switch=False)

    def _switch_timer(self) -> None:
        self._prompt_and_start(switch=True)

    def _prompt_and_start(self, *, switch: bool) -> None:
        """Ask for the activity title and category, then start (or switch) the timer."""
        if not self._ensure_categories():
            return

        title, ok = QInputDialog.getText(self, "Активность", "Название активности:")
        if not ok or not title.strip():
            return

        categories = self._categories.list_categories()
        names = [category.name for category in categories]
        name, ok = QInputDialog.getItem(self, "Категория", "Выберите категорию:", names, 0, False)
        if not ok:
            return

        category = next((c for c in categories if c.name == name), None)
        if category is None:
            QMessageBox.warning(self, "Ошибка", f"Категория '{name}' не найдена")
            return

        with self._reporting_errors():
            start = self._timer.switch if switch else self._timer.start
            start(category.id, title.strip())

        self._refresh_all()

    def _stop_timer(self) -> None:
        with self._reporting_errors():
            self._timer.stop()
            self._refresh_all()

    def _show_analytics(self) -> None:
        """Show a summary for a chosen period ending at the current day."""
        label, ok = QInputDialog.getItem(
            self, "Аналитика", "Период:", list(_ANALYTICS_PERIODS), 0, False
        )
        if not ok:
            return

        days = _ANALYTICS_PERIODS[label]
        start = self._current_day - timedelta(days=days - 1)
        stats = self._analytics.for_date_range(start, self._current_day)

        lines = [
            f"Всего: {stats.formatted_total}",
            f"Активностей: {stats.activity_count}",
            "",
        ]
        for category in stats.categories:
            percent = compute_category_percentage(category.seconds, stats.total_seconds)
            lines.append(f"{category.name}: {category.formatted_duration} ({percent}%)")

        period = (
            self._current_day.strftime("%d.%m.%Y")
            if days == 1
            else f"{start.strftime('%d.%m.%Y')} – {self._current_day.strftime('%d.%m.%Y')}"
        )
        QMessageBox.information(self, f"Статистика за {period}", "\n".join(lines))

    def _show_history(self) -> None:
        """Jump to a chosen day."""
        dialog = DateDialog(self._current_day, self)
        if dialog.exec():
            self._set_day(dialog.selected_day())

    def closeEvent(self, event: QCloseEvent) -> None:
        self._tick_timer.stop()
        self._sync_timer.stop()
        super().closeEvent(event)
