"""Color utility functions."""

from __future__ import annotations

import random
import re

_HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{6}")

CATEGORY_PALETTE: tuple[str, ...] = (
    "#8caaee",  # blue
    "#a6d189",  # green
    "#ef9f76",  # peach
    "#ca9ee6",  # mauve
    "#81c8be",  # teal
    "#e5c890",  # yellow
    "#ea999c",  # maroon
    "#f4b8e4",  # pink
    "#99d1db",  # sky
    "#babbf1",  # lavender
)


def random_hex_color() -> str:
    """Pick a random color from the theme palette."""
    return random.choice(CATEGORY_PALETTE)


def is_valid_hex_color(color: str) -> bool:
    """Check if a string is a valid #rrggbb color."""
    return _HEX_COLOR_RE.fullmatch(color) is not None
