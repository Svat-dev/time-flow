"""Main application window."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, TypeVar

from PySide6.QtCore import QPropertyAnimation, Qt, QTimer
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QWidget,
)

from app.config import CONFIG
from app.database import Database
from models.analytics import DayAnalytics
from services.activity_service import ActivityService, ActivityValidationError
from services.analytics_service import AnalyticsService
from services.category_service import CategoryService, CategoryValidationError
from services.timer_service import TimerError, TimerService
from ui.dialogs.activity_dialog import ActivityDialog
from ui.dialogs.category_dialog import CategoryDialog
from ui.widgets.category_row_widget import CategoryRowWidget
from ui.widgets.timeline_widget import TimelineWidget
from ui.windows.ui_main_window import Ui_MainWindow

if TYPE_CHECKING:
    pass

WidgetType = TypeVar("WidgetType", bound=QWidget)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(
        self,
        db: Database,
        category_service: CategoryService,
        activity_service: ActivityService,
        timer_service: TimerService,
        analytics_service: AnalyticsService,
    ) -> None:
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)  # type: ignore[no-untyped-call]

        self._db = db
        self._categories = category_service
        self._activities = activity_service
        self._timer = timer_service
        self._analytics = analytics_service

        self._current_day: date = date.today()
        self._is_refreshing: bool = False
        self._timeline: TimelineWidget | None = None
        self._start_button: QPushButton | None = None
        self._card_animations: list[QPropertyAnimation] = []

        self._setup_ui_enhancements()
        self._install_timeline()
        self._connect_signals()

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_live_timer)
        self._clock_timer.start(CONFIG.ui.clock_tick_interval_ms)

        self._periodic_timer = QTimer(self)
        self._periodic_timer.timeout.connect(self._periodic_refresh)
        self._periodic_timer.start(CONFIG.ui.refresh_interval_ms)

        self.refresh_all()

    def _setup_ui_enhancements(self) -> None:
        """Apply runtime UI tweaks."""
        self._style_sidebar_buttons()
        self.ui.timelinePlaceholder.hide()

    def _style_sidebar_buttons(self) -> None:
        """Apply checkable behavior to sidebar buttons."""
        for btn_name in (
            "todayButton",
            "analyticsButton",
            "historyButton",
            "settingsButton",
        ):
            btn = getattr(self.ui, btn_name, None)
            if btn:
                btn.setCheckable(True)

    def _get_widget(
        self,
        name: str,
        expected_type: type[WidgetType],
    ) -> WidgetType:
        """Get a widget from the UI by name with type checking."""
        widget = getattr(self.ui, name, None)

        if widget is None:
            raise RuntimeError(f"Required widget '{name}' not found in main_window.ui")

        if not isinstance(widget, expected_type):
            raise TypeError(
                f"Widget '{name}' must be {expected_type.__name__}, "
                f"got {type(widget).__name__}"
            )

        return widget

    def _get_layout(self, widget: QWidget, name: str) -> QBoxLayout:
        """Get the layout of a widget with type checking."""
        layout = widget.layout()

        if layout is None:
            raise RuntimeError(f"Widget '{name}' has no layout. Check main_window.ui.")

        if not isinstance(layout, QBoxLayout):
            raise TypeError(
                f"Layout of '{name}' must be QBoxLayout, "
                f"got {type(layout).__name__}"
            )

        return layout

    def _get_ui_layout(self, name: str) -> QBoxLayout:
        """Get a layout directly from the UI object."""
        layout = getattr(self.ui, name, None)

        if layout is None:
            raise RuntimeError(f"Required layout '{name}' not found in main_window.ui")

        if not isinstance(layout, QBoxLayout):
            raise TypeError(
                f"Object '{name}' must be QBoxLayout, " f"got {type(layout).__name__}"
            )

        return layout

    def _install_timeline(self) -> None:
        """Replace placeholder with actual timeline widget."""
        placeholder = self._get_widget("timelinePlaceholder", QFrame)
        timeline_card = self._get_widget("timelineCard", QFrame)

        parent = placeholder.parentWidget()
        if parent is None:
            raise RuntimeError("timelinePlaceholder has no parent widget")

        parent_layout = self._get_layout(parent, "timelineCard parent")
        placeholder_index = parent_layout.indexOf(placeholder)

        if placeholder_index < 0:
            raise RuntimeError("timelinePlaceholder not found in parent layout")

        parent_layout.removeWidget(placeholder)
        placeholder.deleteLater()

        self._timeline = TimelineWidget(timeline_card)
        self._timeline.setObjectName("timelineWidget")
        parent_layout.insertWidget(placeholder_index, self._timeline)

        self._start_button = QPushButton("Запустить")
        self._start_button.setObjectName("startTimerButton")
        self._start_button.setProperty("primary", True)
        self._start_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._start_button.clicked.connect(lambda: self._start_prompt(switch=False))

        timer_buttons_layout = self._get_ui_layout("timerButtonsLayout")
        timer_buttons_layout.insertWidget(0, self._start_button)

        self._timeline.entry_selected.connect(self.edit_activity)

    def _connect_signals(self) -> None:
        """Connect UI signals to handlers."""
        self._get_widget("addEntryButton", QPushButton).clicked.connect(
            self.add_activity
        )

        self._get_widget("todayButton", QPushButton).clicked.connect(
            lambda: self._navigate_to("today")
        )
        self._get_widget("analyticsButton", QPushButton).clicked.connect(
            self.show_analytics
        )
        self._get_widget("historyButton", QPushButton).clicked.connect(
            self.show_history
        )
        self._get_widget("settingsButton", QPushButton).clicked.connect(
            self.manage_categories
        )

        self._get_widget("categoryFilter", QComboBox).currentIndexChanged.connect(
            self._on_category_filter_changed
        )

        self._get_widget("stopTimerButton", QPushButton).clicked.connect(
            self.stop_timer
        )
        self._get_widget("switchTimerButton", QPushButton).clicked.connect(
            self.switch_timer
        )

    def refresh_all(self) -> None:
        """Refresh all UI components."""
        if self._is_refreshing:
            return

        self._is_refreshing = True
        try:
            self._update_date_label()
            self.refresh_filter()
            self._refresh_timeline()
            self._refresh_analytics()
            self._refresh_timer()
        finally:
            self._is_refreshing = False

    def _update_date_label(self) -> None:
        """Update the date label in the header."""
        today = self._current_day
        if today == date.today():
            label_text = today.strftime("%A, %d %B %Y")
            self.ui.pageTitle.setText("Сегодня")
        else:
            label_text = today.strftime("%A, %d %B %Y")
            self.ui.pageTitle.setText(today.strftime("%d.%m.%Y"))
        self.ui.dateLabel.setText(label_text)

    def refresh_filter(self) -> None:
        """Refresh the category filter combo box."""
        combo = self._get_widget("categoryFilter", QComboBox)
        selected_category_id = combo.currentData()

        combo.blockSignals(True)
        try:
            combo.clear()
            combo.addItem("Все категории", None)

            for category in self._categories.list_categories():
                combo.addItem(category.name, category.id)

            idx = combo.findData(selected_category_id)
            combo.setCurrentIndex(max(0, idx))
        finally:
            combo.blockSignals(False)

    def _refresh_timeline(self) -> None:
        """Refresh the timeline widget."""
        if self._timeline is None:
            return

        category_id = self._get_widget("categoryFilter", QComboBox).currentData()
        entries = self._activities.list_for_day(self._current_day)

        self._timeline.set_entries(entries, self._current_day, category_id)

    def _refresh_analytics(self) -> None:
        """Refresh analytics summary cards."""
        stats = self._analytics.for_day(self._current_day)

        self.ui.trackedValue.setText(stats.formatted_total)
        self.ui.trackedHint.setText("Учтённое время")

        self.ui.activitiesValue.setText(str(stats.activity_count))
        self.ui.activitiesHint.setText(
            "За текущий день"
            if self._current_day == date.today()
            else f"За {self._current_day.strftime('%d.%m.%Y')}"
        )

        top_cat = stats.top_category
        if top_cat:
            pct = top_cat.seconds * 100 // max(1, stats.total_seconds)
            self.ui.topCategoryValue.setText(top_cat.name)
            self.ui.topCategoryHint.setText(f"{top_cat.formatted_duration} · {pct}%")
        else:
            self.ui.topCategoryValue.setText("—")
            self.ui.topCategoryHint.setText("Пока нет данных")

        self._refresh_category_breakdown(stats)

    def _refresh_category_breakdown(self, stats: DayAnalytics) -> None:
        """Refresh the category breakdown list."""
        content_widget = self._get_widget("categoriesContent", QWidget)
        layout = self._get_layout(content_widget, "categoriesContent")

        while layout.count():
            item = layout.takeAt(0)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()

        total_seconds = max(1, stats.total_seconds)

        if not stats.categories:
            empty_label = QLabel("Нет данных за этот день")
            empty_label.setObjectName("emptyLabel")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(empty_label)
            return

        for category in stats.categories:
            row = CategoryRowWidget(
                category_name=category.name,
                category_color=category.color,
                duration_seconds=category.seconds,
                total_seconds=total_seconds,
                parent=content_widget,
            )
            layout.addWidget(row)

    def _refresh_timer(self) -> None:
        """Refresh the timer card."""
        active_entry = self._timer.current()
        is_running = active_entry is not None

        stop_btn = self._get_widget("stopTimerButton", QPushButton)
        switch_btn = self._get_widget("switchTimerButton", QPushButton)

        stop_btn.setEnabled(is_running)
        switch_btn.setEnabled(is_running)

        if self._start_button:
            self._start_button.setVisible(not is_running)

        if active_entry is None:
            self.ui.timerActivityName.setText("Нет активной активности")
            self.ui.timerCategory.setText("")
            self.ui.timerValue.setText("00:00:00")
            self.ui.timerCategory.setStyleSheet("")
            return

        self.ui.timerActivityName.setText(active_entry.title)
        self.ui.timerCategory.setText(f"●  {active_entry.category_name}")
        self.ui.timerCategory.setStyleSheet(f"color: {active_entry.category_color};")

        elapsed = self._timer.elapsed_seconds()
        hours, remainder = divmod(elapsed, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.ui.timerValue.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")

    def _update_live_timer(self) -> None:
        """Update live timer display (called every second)."""
        active_entry = self._timer.current()
        if active_entry is not None:
            elapsed = self._timer.elapsed_seconds()
            hours, remainder = divmod(elapsed, 3600)
            minutes, seconds = divmod(remainder, 60)
            self.ui.timerValue.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")

    def _periodic_refresh(self) -> None:
        """Periodic refresh of timeline and analytics (called every 5 seconds)."""
        if not self._is_refreshing:
            self._refresh_timeline()
            self._refresh_analytics()

    def _on_category_filter_changed(self) -> None:
        """Handle category filter change."""
        self._refresh_timeline()

    def _navigate_to(self, view: str) -> None:
        """Handle navigation between views."""

        for btn_name in (
            "todayButton",
            "analyticsButton",
            "historyButton",
            "settingsButton",
        ):
            btn = getattr(self.ui, btn_name, None)
            if btn and btn.isCheckable():
                target_name = f"{view}Button" if view != "today" else "todayButton"
                btn.setChecked(btn_name == target_name)

        if view == "today":
            self._current_day = date.today()
            self.refresh_all()
        elif view == "analytics":
            self.show_analytics()
        elif view == "history":
            self.show_history()

    def manage_categories(self) -> None:
        """Show category management menu."""
        settings_btn = self._get_widget("settingsButton", QPushButton)
        menu = QMenu(self)
        menu.setObjectName("categoryMenu")

        add_action = menu.addAction("Добавить категорию")
        menu.addSeparator()

        edit_actions = {}
        for category in self._categories.list_categories():
            action = menu.addAction(f"Изменить: {category.name}")
            edit_actions[action] = category

        menu.addSeparator()

        archive_actions = {}
        active_cats = self._categories.list_categories()
        all_cats = self._categories.list_categories(include_archived=True)

        for category in active_cats:
            action = menu.addAction(f"Архивировать: {category.name}")
            archive_actions[action] = category

        for category in all_cats:
            if category.is_archived:
                action = menu.addAction(f"Восстановить: {category.name}")
                archive_actions[action] = category

        chosen = menu.exec(settings_btn.mapToGlobal(settings_btn.rect().bottomLeft()))
        if chosen is None:
            return

        try:
            if chosen == add_action:
                dialog = CategoryDialog(self)
                if dialog.exec():
                    self._categories.create(*dialog.values())

            elif chosen in edit_actions:
                category = edit_actions[chosen]
                dialog = CategoryDialog(self, category)
                if dialog.exec():
                    self._categories.update(category.id, *dialog.values())

            elif chosen in archive_actions:
                category = archive_actions[chosen]
                if category.is_archived:
                    self._categories.restore(category.id)
                else:
                    self._categories.archive(category.id)

        except (CategoryValidationError, Exception) as e:
            QMessageBox.warning(self, "Ошибка", str(e))

        self.refresh_all()

    def add_activity(self) -> None:
        """Add a new manual activity."""
        categories = self._categories.list_categories()
        if not categories:
            QMessageBox.information(self, "Категории", "Сначала создайте категорию.")
            self.manage_categories()
            return

        dialog = ActivityDialog(categories, self)
        if not dialog.exec():
            return

        try:
            self._activities.create_manual(*dialog.values())
            self.refresh_all()
        except (ActivityValidationError, Exception) as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    def edit_activity(self, entry_id: int) -> None:
        """Edit an existing activity."""
        entry = self._activities.get_by_id(entry_id)

        if entry is None:
            QMessageBox.warning(self, "Ошибка", f"Запись с id={entry_id} не найдена")
            return

        if entry.ended_at is None:

            return

        dialog = ActivityDialog(self._categories.list_categories(), self, entry)
        if dialog.exec():
            try:
                self._activities.update(entry_id, *dialog.values())
                self.refresh_all()
            except (ActivityValidationError, Exception) as e:
                QMessageBox.warning(self, "Ошибка", str(e))
            return

        answer = QMessageBox.question(
            self,
            "Удалить запись?",
            "Удалить выбранную активность?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            try:
                self._activities.delete(entry_id)
                self.refresh_all()
            except Exception as e:
                QMessageBox.warning(self, "Ошибка", str(e))

    def _start_prompt(self, switch: bool = False) -> None:
        """Prompt for activity details and start timer."""
        categories = self._categories.list_categories()
        if not categories:
            QMessageBox.information(self, "Категории", "Сначала создайте категорию.")
            self.manage_categories()
            return

        title, ok = QInputDialog.getText(self, "Активность", "Название активности:")
        if not ok or not title.strip():
            return

        cat_names = [c.name for c in categories]
        cat_name, ok = QInputDialog.getItem(
            self, "Категория", "Выберите категорию:", cat_names, 0, False
        )
        if not ok:
            return

        selected_cat = next((c for c in categories if c.name == cat_name), None)
        if selected_cat is None:
            QMessageBox.warning(self, "Ошибка", f"Категория '{cat_name}' не найдена")
            return

        try:
            if switch:
                self._timer.switch(selected_cat.id, title.strip())
            else:
                self._timer.start(selected_cat.id, title.strip())
        except (TimerError, Exception) as e:
            QMessageBox.warning(self, "Ошибка", str(e))

        self.refresh_all()

    def stop_timer(self) -> None:
        """Stop the active timer."""
        try:
            self._timer.stop()
            self.refresh_all()
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    def switch_timer(self) -> None:
        """Switch to a new timer."""
        self._start_prompt(switch=True)

    def show_analytics(self) -> None:
        """Show detailed analytics dialog."""
        stats = self._analytics.for_day(self._current_day)

        lines = [
            f"Всего: {stats.formatted_total}",
            f"Активностей: {stats.activity_count}",
            "",
        ]

        for cat in stats.categories:
            pct = round(cat.seconds * 100 / max(1, stats.total_seconds))
            lines.append(f"{cat.name}: {cat.formatted_duration} ({pct}%)")

        QMessageBox.information(
            self,
            f"Статистика за {self._current_day.strftime('%d.%m.%Y')}",
            "\n".join(lines),
        )

    def show_history(self) -> None:
        """Show history view (placeholder)."""
        QMessageBox.information(
            self,
            "История",
            "История по датам будет реализована в следующей версии.",
        )

    def closeEvent(self, event: QCloseEvent) -> None:
        """Handle window close event."""
        self._clock_timer.stop()
        self._periodic_timer.stop()

        for anim in self._card_animations:
            anim.stop()

        super().closeEvent(event)
