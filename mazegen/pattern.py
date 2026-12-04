"""Centered '42' obstacle pattern computation for A-Maze-ing."""

from __future__ import annotations

from typing import Optional, Set, Tuple

from mazegen.grid import Cell

PATTERN_42: Tuple[Tuple[int, ...], ...] = (
    (1, 0, 1, 0, 1, 1, 1),
    (1, 0, 1, 0, 0, 0, 1),
    (1, 1, 1, 0, 1, 1, 1),
    (0, 0, 1, 0, 1, 0, 0),
    (0, 0, 1, 0, 1, 1, 1),
)


def compute_pattern_cells(
    width: int,
    height: int,
    entry_cell: Cell,
    exit_cell: Cell,
) -> Tuple[Set[Cell], Optional[str]]:
    """Compute centered '42' obstacle cells and an optional omission notice.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.
        entry_cell: Entry position as (row, col).
        exit_cell: Exit position as (row, col).

    Returns:
        A tuple of (blocked_cells, warning_message). When the maze is too small
        or entry/exit overlaps the pattern, blocked_cells is empty and
        warning_message explains why.
    """
    pat_h = len(PATTERN_42)
    pat_w = len(PATTERN_42[0])
    if height < pat_h + 2 or width < pat_w + 2:
        warning = (
            f"Notice: maze size ({width}x{height}) is too small "
            "for the '42' pattern; pattern omitted."
        )
        return set(), warning

    top = (height - pat_h) // 2
    left = (width - pat_w) // 2
    cells: Set[Cell] = set()
    for r_off, pat_row in enumerate(PATTERN_42):
        for c_off, bit in enumerate(pat_row):
            if bit:
                cells.add((top + r_off, left + c_off))

    if entry_cell in cells or exit_cell in cells:
        warning = (
            "Notice: entry or exit overlaps the centered '42' pattern; "
            "pattern omitted."
        )
        return set(), warning

    return cells, None
