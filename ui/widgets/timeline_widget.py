"""Timeline widget for visualizing daily activities.

Цвета задаются из resources/styles/app.qss через Qt-свойства
(``qproperty-gridColor`` и т.д.), поэтому в коде нет захардкоженных hex-значений.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from PySide6.QtCore import Property, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetrics,
    QMouseEvent,
    QPainter,
    QPen,
    QResizeEvent,
    QShowEvent,
)
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
    QWidget,
)

from models.activity import Activity
from models.analytics import format_duration

SECONDS_IN_DAY = 86400


def _color_property(attr: str) -> Property:
    """Qt-свойство типа QColor, доступное из QSS (``qproperty-<name>``)."""

    def getter(self: TimelineWidget) -> QColor:
        return getattr(self, attr)

    def setter(self: TimelineWidget, value: QColor) -> None:
        setattr(self, attr, QColor(value))
        self._request_redraw()

    return Property(QColor, getter, setter)


@dataclass(slots=True)
class _Placement:
    """Положение записи на таймлайне: интервал и колонка среди пересекающихся."""

    entry: Activity
    start: datetime
    end: datetime
    column: int = 0
    columns: int = 1


class _EntryItem(QGraphicsRectItem):
    """Прямоугольник записи: кликабельный, с подсветкой при наведении."""

    def __init__(self, entry_id: int, rect: QRectF, color: QColor) -> None:
        super().__init__(rect)
        self.entry_id = entry_id
        self._color = color
        self.setBrush(QBrush(color))
        self.setAcceptHoverEvents(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def hoverEnterEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        self.setBrush(QBrush(self._color.lighter(115)))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event) -> None:  # type: ignore[no-untyped-def]
        self.setBrush(QBrush(self._color))
        super().hoverLeaveEvent(event)


class TimelineWidget(QGraphicsView):
    """Вертикальная шкала суток с записями времени.

    * Высота часа фиксирована, сутки прокручиваются.
    * Пересекающиеся записи раскладываются по колонкам, а не рисуются друг на друге.
    * Клик по записи испускает ``entry_selected``.
    """

    entry_selected = Signal(int)

    LEFT_MARGIN = 56
    RIGHT_MARGIN = 12
    TOP_MARGIN = 16
    BOTTOM_MARGIN = 16
    HOUR_HEIGHT = 56
    ENTRY_GAP = 2
    ENTRY_COLUMN_GAP = 3
    MIN_ENTRY_HEIGHT = 6
    LABEL_MIN_HEIGHT = 20
    TIME_LABEL_MIN_HEIGHT = 40
    MIN_HEIGHT = 300

    gridColor = _color_property("_grid_color")
    axisColor = _color_property("_axis_color")
    hourLabelColor = _color_property("_hour_label_color")
    nowColor = _color_property("_now_color")
    entryBorderColor = _color_property("_entry_border_color")
    entryTextDarkColor = _color_property("_entry_text_dark_color")
    entryTextLightColor = _color_property("_entry_text_light_color")

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        # Значения по умолчанию на случай, если QSS не загружен.
        self._grid_color = QColor(Qt.GlobalColor.darkGray)
        self._axis_color = QColor(Qt.GlobalColor.gray)
        self._hour_label_color = QColor(Qt.GlobalColor.gray)
        self._now_color = QColor(Qt.GlobalColor.red)
        self._entry_border_color = QColor(Qt.GlobalColor.black)
        self._entry_text_dark_color = QColor(Qt.GlobalColor.black)
        self._entry_text_light_color = QColor(Qt.GlobalColor.white)

        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing
        )
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setFrameShape(QGraphicsView.Shape.NoFrame)
        self.setMinimumHeight(self.MIN_HEIGHT)

        self._hour_font = QFont("Inter", 8)
        self._entry_font = QFont("Inter", 8, QFont.Weight.Bold)
        self._entry_time_font = QFont("Inter", 8)
        self._now_font = QFont("Inter", 9, QFont.Weight.Bold)

        self._day: date = date.today()
        self._entries: list[Activity] = []
        self._category_id: int | None = None

        self._hours_height = 24 * self.HOUR_HEIGHT
        self._content_width = 0.0
        self._drawn_width = -1
        self._redraw_pending = False
        self._autoscroll_pending = True

    # ------------------------------------------------------------------ API

    @property
    def day(self) -> date:
        return self._day

    def set_entries(
        self,
        entries: list[Activity],
        day: datetime | date | None = None,
        category_id: int | None = None,
    ) -> None:
        """Заменить записи, день и фильтр категории (``None`` — все категории)."""
        if day is not None:
            new_day = day.date() if isinstance(day, datetime) else day
            if new_day != self._day:
                self._day = new_day
                self._autoscroll_pending = True
        self._entries = entries
        self._category_id = category_id
        self._redraw()

    def set_category_filter(self, category_id: int | None) -> None:
        if category_id != self._category_id:
            self._category_id = category_id
            self._redraw()

    # --------------------------------------------------------------- events

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if self.viewport().width() != self._drawn_width:
            self._redraw()

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self._redraw()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())
            while item is not None and not isinstance(item, _EntryItem):
                item = item.parentItem()
            if isinstance(item, _EntryItem):
                self.entry_selected.emit(item.entry_id)
                return
        super().mousePressEvent(event)

    # -------------------------------------------------------------- drawing

    def _request_redraw(self) -> None:
        """Отложенная перерисовка: QSS выставляет несколько свойств подряд."""
        if not self._redraw_pending:
            self._redraw_pending = True
            QTimer.singleShot(0, self._redraw)

    def _redraw(self) -> None:
        self._redraw_pending = False

        width = self.viewport().width()
        self._drawn_width = width
        self._content_width = max(200.0, float(width - self.LEFT_MARGIN - self.RIGHT_MARGIN))

        self._scene.clear()
        self._scene.setSceneRect(
            0,
            0,
            self.LEFT_MARGIN + self._content_width + self.RIGHT_MARGIN,
            self.TOP_MARGIN + self._hours_height + self.BOTTOM_MARGIN,
        )

        placements = self._visible_placements()
        self._draw_grid()
        self._draw_entries(placements)
        self._draw_now_indicator()

        if self._autoscroll_pending and self.isVisible():
            self._autoscroll_pending = False
            self._scroll_to_relevant_time(placements)

    def _y_at(self, moment: datetime) -> float:
        start_day = datetime.combine(self._day, time.min)
        seconds = (moment - start_day).total_seconds()
        return self.TOP_MARGIN + seconds / SECONDS_IN_DAY * self._hours_height

    def _draw_grid(self) -> None:
        grid_pen = QPen(self._grid_color, 1)
        grid_pen.setCosmetic(True)
        axis_pen = QPen(self._axis_color, 1)
        axis_pen.setCosmetic(True)
        label_height = QFontMetrics(self._hour_font).height()

        x_right = self.LEFT_MARGIN + self._content_width
        for hour in range(25):
            y = self.TOP_MARGIN + hour * self.HOUR_HEIGHT
            self._scene.addLine(self.LEFT_MARGIN, y, x_right, y, grid_pen)

            if hour < 24:
                label = self._scene.addSimpleText(f"{hour:02d}:00", self._hour_font)
                label.setBrush(QBrush(self._hour_label_color))
                label.setPos(6, y - label_height / 2)

        self._scene.addLine(
            self.LEFT_MARGIN,
            self.TOP_MARGIN,
            self.LEFT_MARGIN,
            self.TOP_MARGIN + self._hours_height,
            axis_pen,
        )

    def _visible_placements(self) -> list[_Placement]:
        """Записи выбранного дня и категории, обрезанные по границам суток."""
        start_day = datetime.combine(self._day, time.min)
        end_day = start_day + timedelta(days=1)
        now = datetime.now()

        placements: list[_Placement] = []
        for entry in self._entries:
            if self._category_id is not None and entry.category_id != self._category_id:
                continue
            start = max(entry.started_at, start_day)
            end = min(entry.ended_at or now, end_day)
            if end > start:
                placements.append(_Placement(entry, start, end))

        placements.sort(key=lambda p: (p.start, p.end))
        self._assign_columns(placements)
        return placements

    @staticmethod
    def _assign_columns(placements: list[_Placement]) -> None:
        """Разложить пересекающиеся записи по колонкам (как в календарях).

        ``placements`` должен быть отсортирован по началу.
        """
        cluster: list[_Placement] = []
        column_ends: list[datetime] = []

        def close_cluster() -> None:
            for placed in cluster:
                placed.columns = len(column_ends)

        for item in placements:
            if cluster and item.start >= max(p.end for p in cluster):
                close_cluster()
                cluster, column_ends = [], []

            for index, column_end in enumerate(column_ends):
                if item.start >= column_end:
                    item.column = index
                    column_ends[index] = item.end
                    break
            else:
                item.column = len(column_ends)
                column_ends.append(item.end)

            cluster.append(item)

        close_cluster()

    def _draw_entries(self, placements: list[_Placement]) -> None:
        border_pen = QPen(self._entry_border_color, 1)
        area_x = self.LEFT_MARGIN + 4
        area_width = self._content_width - 8

        for placed in placements:
            y1 = self._y_at(placed.start)
            y2 = self._y_at(placed.end)
            height = max(self.MIN_ENTRY_HEIGHT, y2 - y1 - self.ENTRY_GAP)

            column_width = area_width / placed.columns
            x = area_x + placed.column * column_width
            width = column_width - (self.ENTRY_COLUMN_GAP if placed.columns > 1 else 0)

            color = QColor(placed.entry.category_color)
            item = _EntryItem(placed.entry.id, QRectF(x, y1, width, height), color)
            item.setPen(border_pen)
            item.setToolTip(self._tooltip(placed))
            self._scene.addItem(item)

            if height >= self.LABEL_MIN_HEIGHT:
                self._add_entry_labels(item, placed, color, height)

    def _add_entry_labels(
        self,
        parent: QGraphicsRectItem,
        placed: _Placement,
        color: QColor,
        height: float,
    ) -> None:
        rect = parent.rect()
        text_color = (
            self._entry_text_dark_color
            if color.lightness() > 140
            else self._entry_text_light_color
        )
        available = int(max(0.0, rect.width() - 12))
        title_metrics = QFontMetrics(self._entry_font)

        title = QGraphicsSimpleTextItem(
            title_metrics.elidedText(
                placed.entry.title, Qt.TextElideMode.ElideRight, available
            ),
            parent,
        )
        title.setFont(self._entry_font)
        title.setBrush(QBrush(text_color))
        title.setPos(rect.x() + 6, rect.y() + 2)

        if height >= self.TIME_LABEL_MIN_HEIGHT:
            span = f"{placed.start:%H:%M}–{placed.end:%H:%M}"
            subtitle = QGraphicsSimpleTextItem(
                QFontMetrics(self._entry_time_font).elidedText(
                    span, Qt.TextElideMode.ElideRight, available
                ),
                parent,
            )
            subtitle.setFont(self._entry_time_font)
            subtitle.setBrush(QBrush(text_color))
            subtitle.setOpacity(0.8)
            subtitle.setPos(rect.x() + 6, rect.y() + 2 + title_metrics.height())

    @staticmethod
    def _tooltip(placed: _Placement) -> str:
        entry = placed.entry
        duration = format_duration(int((placed.end - placed.start).total_seconds()))
        running = " (идёт)" if entry.is_active else ""
        return (
            f"{entry.title}\n"
            f"{entry.category_name}\n"
            f"{placed.start:%H:%M}–{placed.end:%H:%M}{running} · {duration}"
        )

    def _draw_now_indicator(self) -> None:
        now = datetime.now()
        if now.date() != self._day:
            return

        y = self._y_at(now)
        pen = QPen(self._now_color, 2)
        pen.setCosmetic(True)
        line = self._scene.addLine(
            self.LEFT_MARGIN, y, self.LEFT_MARGIN + self._content_width, y, pen
        )
        line.setZValue(10)

        label = self._scene.addSimpleText(f"Сейчас: {now:%H:%M}", self._now_font)
        label.setBrush(QBrush(self._now_color))
        label.setZValue(12)
        label_size = label.boundingRect().size()
        label.setPos(self.LEFT_MARGIN + 8, y - label_size.height() - 2)

        background = self._scene.addRect(
            QRectF(label.pos(), label_size).adjusted(-4, 0, 4, 0),
            QPen(Qt.PenStyle.NoPen),
            QBrush(self._entry_border_color),
        )
        background.setZValue(11)

    def _scroll_to_relevant_time(self, placements: list[_Placement]) -> None:
        """При смене дня показать «сейчас», первую запись или 08:00."""
        now = datetime.now()
        if now.date() == self._day:
            focus_y = self._y_at(now)
        elif placements:
            focus_y = self._y_at(placements[0].start)
        else:
            focus_y = self._y_at(datetime.combine(self._day, time(8, 0)))

        # Фокус — примерно на трети высоты окна.
        top = focus_y - self.viewport().height() / 3
        self.verticalScrollBar().setValue(max(0, int(top)))
