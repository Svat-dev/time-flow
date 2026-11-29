"""Application configuration management."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from app.paths import is_frozen, user_data_dir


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

    refresh_interval_ms: int = 30_000
    clock_tick_interval_ms: int = 1000


@dataclass(frozen=True)
class AppConfig:
    """Main application configuration."""

    database: DatabaseConfig = field(
        default_factory=lambda: DatabaseConfig(path=_resolve_db_path())
    )
    ui: UIConfig = field(default_factory=UIConfig)


def _resolve_db_path() -> Path:
    """Resolve database path from environment or default."""
    env_path = os.environ.get("TIMEFLOW_DB_PATH", "").strip()
    if env_path:
        return Path(env_path)
    if is_frozen():
        return user_data_dir() / "timeflow.db"
    return Path(__file__).resolve().parent.parent / "data" / "timeflow.db"


CONFIG: Final[AppConfig] = AppConfig()
