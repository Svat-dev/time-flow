"""Application initialization and bootstrap."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtWidgets import QApplication, QMessageBox

from app.database import Database
from repositories.category_repository import CategoryRepository
from repositories.time_entry_repository import TimeEntryRepository
from services.activity_service import ActivityService
from services.analytics_service import AnalyticsService
from services.category_service import CategoryService
from services.timer_service import TimerService

if TYPE_CHECKING:
    from ui.windows.main_window import MainWindow

BASE_DIR = Path(__file__).resolve().parent.parent
UI_FILE = BASE_DIR / "ui" / "windows" / "ui_main_window.py"
STYLE_FILE = BASE_DIR / "resources" / "styles" / "app.qss"


class Application:
    """Main application controller."""

    def __init__(self, app: QApplication) -> None:
        self._app = app
        self._db = Database()
        self._main_window: MainWindow | None = None

    def run(self) -> None:
        """Initialize and show the main window."""

        if not UI_FILE.exists():
            result = subprocess.run(
                ["pyside6-uic", str(BASE_DIR / "ui" / "windows" / "main_window.ui"), "-o", str(UI_FILE)],
                capture_output=True,
                text=True,
            )
            if result.returncode:
                QMessageBox.critical(
                    None,
                    "Ошибка UI",
                    result.stderr
                    or "Не удалось сгенерировать Python-код из main_window.ui",
                )
                raise RuntimeError("Run `make ui-generate` after installing PySide6")


        from ui.windows.main_window import MainWindow


        self._db.connect()
        self._db.initialize_database()


        category_repo = CategoryRepository(self._db)
        entry_repo = TimeEntryRepository(self._db)


        self._main_window = MainWindow(
            self._db,
            CategoryService(category_repo),
            ActivityService(entry_repo),
            TimerService(entry_repo),
            AnalyticsService(entry_repo),
        )


        self._app.setStyleSheet(STYLE_FILE.read_text(encoding="utf-8"))


        self._app.aboutToQuit.connect(self._db.disconnect)

        self._main_window.show()


def create_app() -> QApplication:
    """Create and configure the QApplication."""
    app = QApplication([])
    app.setApplicationName("TimeFlow")
    app.setOrganizationName("TimeFlow")
    return app
