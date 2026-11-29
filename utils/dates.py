from __future__ import annotations

from datetime import date, datetime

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


_WEEKDAYS = ("Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье")
_MONTHS = (
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
)


def format_long_date(day: date) -> str:
    """Format a date in Russian, e.g. 'Понедельник, 30 ноября 2026'.

    Names are built in code, so the result does not depend on the OS locale.
    """
    return f"{_WEEKDAYS[day.weekday()]}, {day.day} {_MONTHS[day.month - 1]} {day.year}"
