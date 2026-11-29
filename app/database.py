"""SQLite database connection and schema management."""

from __future__ import annotations

import contextlib
import sqlite3
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, Literal

from app.config import CONFIG


class DatabaseError(RuntimeError):
    """Database operation error."""


class Database:
    """SQLite database connection wrapper with context management."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._db_path = str(db_path) if db_path is not None else str(CONFIG.database.path)
        self._conn: sqlite3.Connection | None = None

    @property
    def path(self) -> Path:
        return Path(self._db_path)

    @property
    def connection(self) -> sqlite3.Connection:
        if self._conn is None:
            raise DatabaseError("Database is not connected. Call connect() first.")
        return self._conn

    def connect(self) -> None:
        """Establish database connection."""
        if self._conn is not None:
            return

        if self._db_path != ":memory:":
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)

        self._conn = sqlite3.connect(
            self._db_path,
            timeout=CONFIG.database.busy_timeout_ms / 1000.0,
        )
        self._conn.row_factory = sqlite3.Row

        if CONFIG.database.enable_foreign_keys:
            self._conn.execute("PRAGMA foreign_keys = ON")
        if CONFIG.database.enable_wal:
            self._conn.execute("PRAGMA journal_mode = WAL")
        self._conn.execute("PRAGMA synchronous = NORMAL")
        self._conn.execute("PRAGMA cache_size = -32768")

    def disconnect(self) -> None:
        """Close database connection."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def initialize_database(self) -> None:
        """Bring the schema up to date (see ``_MIGRATIONS``).

        The schema version is stored in ``PRAGMA user_version``; each migration
        runs once, so future changes to the tables do not need a manual reset.
        """
        row = self.fetch_one("PRAGMA user_version")
        version = row[0] if row else 0
        if version > len(_MIGRATIONS):
            raise DatabaseError(
                "База данных создана более новой версией приложения. Обновите TimeFlow."
            )

        for target, migrate in enumerate(_MIGRATIONS, start=1):
            if version < target:
                migrate(self)
                self.execute(f"PRAGMA user_version = {target}")
                self.commit()

    def _create_base_schema(self) -> None:
        """Migration 1: tables, indexes and the updated_at trigger."""
        self.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id          INTEGER      PRIMARY KEY AUTOINCREMENT,
                name        VARCHAR(100) NOT NULL    COLLATE NOCASE UNIQUE,
                color       VARCHAR(7)   NOT NULL    DEFAULT '#8caaee',
                created_at  DATETIME     NOT NULL    DEFAULT CURRENT_TIMESTAMP,
                is_archived BOOLEAN      NOT NULL    DEFAULT 0,

                CHECK(length(color) = 7 AND substr(color, 1, 1) = '#')
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS time_entries (
                id          INTEGER      PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER      NOT NULL,
                title       VARCHAR(100) NOT NULL,
                description VARCHAR(255),
                started_at  TEXT         NOT NULL,
                ended_at    TEXT                     DEFAULT NULL,
                source      TEXT         NOT NULL    DEFAULT 'timer',
                created_at  DATETIME     NOT NULL    DEFAULT CURRENT_TIMESTAMP,
                updated_at  DATETIME     NOT NULL    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,

                CHECK(source IN ('timer', 'manual')),
                CHECK(ended_at IS NULL OR ended_at >= started_at)
            )
        """)

        for column in ("category_id", "started_at", "ended_at"):
            self.execute(
                f"CREATE INDEX IF NOT EXISTS idx_time_entries_{column} "
                f"ON time_entries({column})"
            )

        self.execute("""
            CREATE TRIGGER IF NOT EXISTS trg_time_entries_updated_at
            AFTER UPDATE ON time_entries FOR EACH ROW
            WHEN NEW.updated_at = OLD.updated_at
            BEGIN
                UPDATE time_entries SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
        """)

    def _enforce_single_active_entry(self) -> None:
        """Migration 2: the database itself allows only one running entry.

        The old index ``UNIQUE(ended_at) WHERE ended_at IS NULL`` never worked,
        because SQLite treats every NULL as different. A unique index on a
        constant expression does. Databases that already contain several running
        entries are repaired first: each older one is closed when the next began.
        """
        rows = self.fetch_all(
            "SELECT id, started_at FROM time_entries WHERE ended_at IS NULL ORDER BY started_at, id"
        )
        for current, following in zip(rows, rows[1:], strict=False):
            self.execute(
                "UPDATE time_entries SET ended_at = ? WHERE id = ?",
                (following["started_at"], current["id"]),
            )

        self.execute("DROP INDEX IF EXISTS idx_time_entries_active")
        self.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_time_entries_single_active
            ON time_entries((1)) WHERE ended_at IS NULL
        """)

    def execute(self, query: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        """Execute a query and return cursor."""
        return self.connection.execute(query, params)

    def fetch_one(self, query: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        """Execute query and fetch one row."""
        cursor = self.execute(query, params)
        result: sqlite3.Row | None = cursor.fetchone()
        return result

    def fetch_all(self, query: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        """Execute query and fetch all rows."""
        return self.execute(query, params).fetchall()

    def commit(self) -> None:
        """Commit current transaction."""
        self.connection.commit()

    def rollback(self) -> None:
        """Rollback current transaction."""
        if self._conn is not None:
            self._conn.rollback()

    def __enter__(self) -> Database:
        self.connect()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: Any,
    ) -> Literal[False]:
        if exc_type:
            self.rollback()
        else:
            self.commit()
        self.disconnect()
        return False

    @contextlib.contextmanager
    def transaction(self) -> Iterator[sqlite3.Cursor]:
        """Context manager for explicit transactions."""
        conn = self.connection
        try:
            yield conn.cursor()
            conn.commit()
        except Exception:
            conn.rollback()
            raise


_MIGRATIONS: tuple[Callable[[Database], None], ...] = (
    Database._create_base_schema,
    Database._enforce_single_active_entry,
)
