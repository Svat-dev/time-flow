"""Reusable category row widget for analytics breakdown."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from models.analytics import compute_category_percentage, format_duration


class CategoryRowWidget(QWidget):
    """Widget displaying a category with its time duration and progress bar.

    Оформление задаётся в resources/styles/app.qss; из кода передаётся только
    цвет категории — он динамический.
    """

    def __init__(
        self,
        category_name: str,
        category_color: str,
        duration_seconds: int,
        total_seconds: int,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(4)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        dot = QLabel("●")
        dot.setObjectName("categoryDot")
        dot.setStyleSheet(f"color: {category_color};")
        dot.setFixedWidth(16)
        top_row.addWidget(dot)

        name_label = QLabel(category_name)
        name_label.setObjectName("categoryName")
        name_label.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )
        top_row.addWidget(name_label)

        time_label = QLabel(format_duration(duration_seconds))
        time_label.setObjectName("categoryDuration")
        time_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        top_row.addWidget(time_label)

        layout.addLayout(top_row)

        progress = QProgressBar()
        progress.setTextVisible(False)
        progress.setRange(0, 100)
        progress.setValue(compute_category_percentage(duration_seconds, total_seconds))
        progress.setStyleSheet(
            f"QProgressBar::chunk {{ background-color: {category_color}; }}"
        )
        layout.addWidget(progress)
