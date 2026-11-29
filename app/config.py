"""Application configuration management."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final


@dataclass(frozen=True)
class DatabaseConfig:
    """Database connection configuration."""

    path: Path
    enable_wal: bool = True
    enable_foreign_keys: bool = True
    busy_timeout_ms: int = 5000


@dataclass(frozen=True)
class UIConfig:
    """UI configuration constants."""

    window_title: str = "TimeFlow"
    window_min_width: int = 1100
    window_min_height: int = 720
    window_default_width: int = 1440
    window_default_height: int = 900
    sidebar_width: int = 240
    right_column_min_width: int = 300
    right_column_max_width: int = 340
    timeline_min_height: int = 400
    category_filter_min_width: int = 160
    category_filter_max_width: int = 220
    refresh_interval_ms: int = 5000
    clock_tick_interval_ms: int = 1000


@dataclass(frozen=True)
class AppConfig:
    """Main application configuration."""

    database: DatabaseConfig = field(
        default_factory=lambda: DatabaseConfig(path=_resolve_db_path())
    )
    ui: UIConfig = field(default_factory=UIConfig)
    debug: bool = os.environ.get("TIMEFLOW_DEBUG", "").lower() in ("1", "true", "yes")


def _default_db_path() -> Path:
    base_dir = Path(__file__).resolve().parent.parent
    return base_dir / "data" / "timeflow.db"


def _resolve_db_path() -> Path:
    """Resolve database path from environment or default."""
    env_path = os.environ.get("TIMEFLOW_DB_PATH", "").strip()
    if env_path:
        return Path(env_path)
    return _default_db_path()


CONFIG: Final[AppConfig] = AppConfig()
