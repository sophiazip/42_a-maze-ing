"""Camada de apresentação em terminal desacoplada do pacote mazegen."""

from display.ascii_renderer import (
    PATTERN_COLORS,
    WALL_THEMES,
    render_ascii,
)
from display.interactive import run_ascii_loop

__all__ = [
    "PATTERN_COLORS",
    "WALL_THEMES",
    "render_ascii",
    "run_ascii_loop",
]
