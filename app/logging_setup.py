"""Logging to a file and a global handler for unexpected errors.

A windowed exe has no console, so without this an unexpected error would make
the app disappear silently.
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from types import TracebackType

from PySide6.QtWidgets import QApplication, QMessageBox

from app.paths import is_frozen, user_data_dir
from app.version import APP_NAME

_MAX_LOG_BYTES = 512 * 1024
_BACKUP_COUNT = 3

logger = logging.getLogger(APP_NAME)


def log_path() -> Path:
    """Log file next to the database."""
    base = user_data_dir() if is_frozen() else Path(__file__).resolve().parent.parent / "data"
    return base / "timeflow.log"


def setup_logging() -> Path:
    """Configure file logging and install the global exception hook."""
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    handler = RotatingFileHandler(
        path, maxBytes=_MAX_LOG_BYTES, backupCount=_BACKUP_COUNT, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)

    sys.excepthook = _handle_exception
    return path


def show_fatal_error(title: str, error: BaseException) -> None:
    """Tell the user what happened and where the details are."""
    if QApplication.instance() is None:
        return
    QMessageBox.critical(None, title, f"{error}\n\nПодробности записаны в файл:\n{log_path()}")


def _handle_exception(
    exc_type: type[BaseException],
    exc_value: BaseException,
    exc_traceback: TracebackType | None,
) -> None:
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    logger.critical("Unhandled exception", exc_info=(exc_type, exc_value, exc_traceback))
    show_fatal_error("Непредвиденная ошибка", exc_value)
