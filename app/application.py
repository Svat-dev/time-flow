"""Application initialization and bootstrap."""

from __future__ import annotations

import ctypes
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.database import Database
from app.logging_setup import logger, setup_logging, show_fatal_error
from app.paths import is_frozen, resource_path
from app.version import APP_ID, APP_NAME, APP_VERSION
from repositories.category_repository import CategoryRepository
from repositories.time_entry_repository import TimeEntryRepository
from services.activity_service import ActivityService
from services.analytics_service import AnalyticsService
from services.category_service import CategoryService
from services.timer_service import TimerService

if TYPE_CHECKING:
    from ui.windows.main_window import MainWindow

_UI_DIR = Path(__file__).resolve().parent.parent / "ui" / "windows"
_UI_SOURCE = _UI_DIR / "main_window.ui"
_UI_GENERATED = _UI_DIR / "ui_main_window.py"
_STYLE_FILE = resource_path("resources", "styles", "app.qss")
_ICON_FILE = resource_path("resources", "icons", "app.png")


class Application:
    """Main application controller."""

    def __init__(self, app: QApplication) -> None:
        self._app = app
        self._db = Database()
        self._main_window: MainWindow | None = None

    def run(self) -> bool:
        """Initialize and show the main window. Returns False if startup failed."""
        setup_logging()
        try:
            self._start()
        except Exception as error:
            logger.exception("Startup failed")
            show_fatal_error("Не удалось запустить TimeFlow", error)
            return False
        return True

    def _start(self) -> None:
        self._ensure_ui_generated()

        # Стили применяются до создания окна: виджеты поляризуются один раз.
        self._app.setStyleSheet(_STYLE_FILE.read_text(encoding="utf-8"))

        # Импорт после генерации ui_main_window.py.
        from ui.windows.main_window import MainWindow

        self._db.connect()
        self._db.initialize_database()
        logger.info("Database ready: %s", self._db.path)

        entry_repository = TimeEntryRepository(self._db)
        self._main_window = MainWindow(
            CategoryService(CategoryRepository(self._db)),
            ActivityService(entry_repository),
            TimerService(entry_repository),
            AnalyticsService(entry_repository),
        )

        self._app.aboutToQuit.connect(self._db.disconnect)
        self._main_window.show()

    @staticmethod
    def _ensure_ui_generated() -> None:
        """Generate ui_main_window.py from the .ui file if it is missing."""
        # В собранном приложении модуль уже внутри архива, а .py на диске нет.
        if is_frozen() or _UI_GENERATED.exists():
            return

        result = subprocess.run(
            ["pyside6-uic", str(_UI_SOURCE), "-o", str(_UI_GENERATED)],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            raise RuntimeError(
                result.stderr or "Не удалось сгенерировать Python-код из main_window.ui. "
                "Выполните `make ui-generate` после установки PySide6."
            )


def create_app() -> QApplication:
    """Create and configure the QApplication."""
    if sys.platform == "win32":
        # Иначе панель задач группирует окно под значком python.exe.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_NAME)
    app.setWindowIcon(QIcon(str(_ICON_FILE)))
    return app
