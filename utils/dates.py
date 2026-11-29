from __future__ import annotations

from datetime import datetime

DB_DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def format_datetime(value: datetime) -> str:
    """Format a datetime the way it is stored in SQLite."""
    return value.strftime(DB_DATETIME_FORMAT)


def parse_datetime(value: str) -> datetime:
    """Parse an ISO datetime string coming from SQLite."""
    return datetime.fromisoformat(value)


def format_clock(seconds: int) -> str:
    """Format seconds as HH:MM:SS."""
    hours, remainder = divmod(max(0, seconds), 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
