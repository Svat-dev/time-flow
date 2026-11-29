"""SQLite database connection and schema management."""

from __future__ import annotations

import contextlib
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Literal

from app.config import CONFIG


class DatabaseError(RuntimeError):
    """Database operation error."""

    pass


class Database:
    """SQLite database connection wrapper with context management."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._db_path_str = (
            str(db_path) if db_path is not None else str(CONFIG.database.path)
        )
        self._conn: sqlite3.Connection | None = None
        self._cursor: sqlite3.Cursor | None = None

    @property
    def path(self) -> Path:
        return Path(self._db_path_str)

    @property
    def connection(self) -> sqlite3.Connection:
        if self._conn is None:
            raise DatabaseError("Database is not connected. Call connect() first.")
        return self._conn

    @property
    def cursor(self) -> sqlite3.Cursor:
        if self._cursor is None:
            raise DatabaseError("Database is not connected. Call connect() first.")
        return self._cursor

    def connect(self) -> None:
        """Establish database connection."""
        if self._conn is not None:
            return

        if self._db_path_str != ":memory:":
            Path(self._db_path_str).parent.mkdir(parents=True, exist_ok=True)

        self._conn = sqlite3.connect(
            self._db_path_str,
            timeout=CONFIG.database.busy_timeout_ms / 1000.0,
        )
        self._conn.row_factory = sqlite3.Row

        if CONFIG.database.enable_foreign_keys:
            self._conn.execute("PRAGMA foreign_keys = ON")
        if CONFIG.database.enable_wal:
            self._conn.execute("PRAGMA journal_mode = WAL")
        self._conn.execute("PRAGMA synchronous = NORMAL")
        self._conn.execute("PRAGMA cache_size = -32768")

        self._cursor = self._conn.cursor()

    def disconnect(self) -> None:
        """Close database connection."""
        if self._cursor is not None:
            self._cursor.close()
            self._cursor = None

        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def initialize_database(self) -> None:
        """Create tables, indexes, and triggers if they don't exist."""
        self._create_schema()
        self._create_indexes()
        self._create_triggers()
        self.commit()

    def _create_schema(self) -> None:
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

        self.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key   VARCHAR(100) PRIMARY KEY,
                value TEXT
            )
        """)

    def _create_indexes(self) -> None:
        self.execute(
            "CREATE INDEX IF NOT EXISTS idx_time_entries_category ON time_entries(category_id)"
        )
        self.execute(
            "CREATE INDEX IF NOT EXISTS idx_time_entries_started_at ON time_entries(started_at)"
        )
        self.execute(
            "CREATE INDEX IF NOT EXISTS idx_time_entries_ended_at ON time_entries(ended_at)"
        )
        self.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_time_entries_active
            ON time_entries(ended_at) WHERE ended_at IS NULL
        """)

    def _create_triggers(self) -> None:
        self.execute("""
            CREATE TRIGGER IF NOT EXISTS trg_time_entries_updated_at
            AFTER UPDATE ON time_entries FOR EACH ROW
            WHEN NEW.updated_at = OLD.updated_at
            BEGIN
                UPDATE time_entries SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
            END
        """)

    def execute(self, query: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        """Execute a query and return cursor."""
        if self._conn is None:
            raise DatabaseError("Database is not connected. Call connect() first.")
        return self._conn.execute(query, params)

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
        if self._conn is None:
            raise DatabaseError("Database is not connected.")
        self._conn.commit()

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
        if self._conn is None:
            raise DatabaseError("Database is not connected.")
        try:
            yield self._conn.cursor()
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise
