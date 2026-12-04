"""Hexadecimal serialization and file export for A-Maze-ing."""

from __future__ import annotations

from typing import List

from mazegen.grid import Coord, Grid


def to_hex_rows(grid: Grid) -> List[str]:
    """Serialize the maze grid as uppercase hexadecimal strings."""
    return ["".join(f"{cell:X}" for cell in row) for row in grid]


def format_maze_output(
    grid: Grid,
    entry: Coord,
    exit_: Coord,
    path: str,
) -> str:
    """Format the hexadecimal grid, coordinates, and shortest path as text."""
    lines = to_hex_rows(grid)
    lines.append("")
    lines.append(f"{entry[0]},{entry[1]}")
    lines.append(f"{exit_[0]},{exit_[1]}")
    lines.append(path)
    return "\n".join(lines) + "\n"


def write_maze_output(
    filepath: str,
    grid: Grid,
    entry: Coord,
    exit_: Coord,
    path: str,
) -> None:
    """Write the formatted maze output to filepath."""
    content = format_maze_output(grid, entry, exit_, path)
    with open(filepath, "w", encoding="utf-8") as stream:
        stream.write(content)
