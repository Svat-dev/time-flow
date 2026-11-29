"""Color utility functions."""

from __future__ import annotations

import random


# Акценты Catppuccin Frappé: случайный цвет не должен выбиваться из темы.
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
    """Check if a string is a valid hex color."""
    import re
    return bool(re.fullmatch(r"^#[0-9a-fA-F]{6}$", color))


def lighten_color(color: str, factor: float = 0.2) -> str:
    """Lighten a hex color by a factor (0.0 to 1.0)."""
    if not is_valid_hex_color(color):
        return color
    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    r = min(255, int(r + (255 - r) * factor))
    g = min(255, int(g + (255 - g) * factor))
    b = min(255, int(b + (255 - b) * factor))
    return f"#{r:02x}{g:02x}{b:02x}"


def darken_color(color: str, factor: float = 0.2) -> str:
    """Darken a hex color by a factor (0.0 to 1.0)."""
    if not is_valid_hex_color(color):
        return color
    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    r = max(0, int(r * (1 - factor)))
    g = max(0, int(g * (1 - factor)))
    b = max(0, int(b * (1 - factor)))
    return f"#{r:02x}{g:02x}{b:02x}"
