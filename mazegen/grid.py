"""Grid types, wall bitflags, and geometric helpers for A-Maze-ing."""

from __future__ import annotations

from enum import IntFlag
from typing import Dict, List, Set, Tuple

Cell = Tuple[int, int]  # (row, col)
Coord = Tuple[int, int]  # (x, y)
Grid = List[List[int]]


class Direction(IntFlag):
    """Cardinal wall bitflags matching the hexadecimal output specification."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def opposite(self) -> "Direction":
        """Return the opposite cardinal direction."""
        return OPPOSITE_DIRECTION[self]

    @property
    def step(self) -> Cell:
        """Return the (d_row, d_col) offset for this direction."""
        return DIRECTION_STEPS[self]

    @property
    def letter(self) -> str:
        """Return the single-letter code ('N', 'E', 'S', 'W')."""
        return DIRECTION_LETTERS[self]


OPPOSITE_DIRECTION: Dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
}

DIRECTION_STEPS: Dict[Direction, Cell] = {
    Direction.NORTH: (-1, 0),
    Direction.EAST: (0, 1),
    Direction.SOUTH: (1, 0),
    Direction.WEST: (0, -1),
}

DIRECTION_LETTERS: Dict[Direction, str] = {
    Direction.NORTH: "N",
    Direction.EAST: "E",
    Direction.SOUTH: "S",
    Direction.WEST: "W",
}

MOVE_OFFSETS: Dict[Direction, Coord] = {
    Direction.NORTH: (0, -1),
    Direction.EAST: (1, 0),
    Direction.SOUTH: (0, 1),
    Direction.WEST: (-1, 0),
}

ALL_WALLS: int = int(
    Direction.NORTH | Direction.EAST | Direction.SOUTH | Direction.WEST
)


def validate_dimensions(
    width: int,
    height: int,
    entry: Coord,
    exit_: Coord,
) -> None:
    """Validate maze dimensions and entry/exit coordinate bounds."""
    if width <= 0 or height <= 0:
        raise ValueError(
            f"WIDTH and HEIGHT must be positive (got {width}x{height})."
        )
    ex, ey = entry
    if not (0 <= ex < width and 0 <= ey < height):
        raise ValueError(
            f"ENTRY {entry} is out of bounds for {width}x{height} maze."
        )
    xx, xy = exit_
    if not (0 <= xx < width and 0 <= xy < height):
        raise ValueError(
            f"EXIT {exit_} is out of bounds for {width}x{height} maze."
        )
    if entry == exit_:
        raise ValueError(
            f"ENTRY and EXIT must be different cells (both are {entry})."
        )


def create_closed_grid(width: int, height: int) -> Grid:
    """Create a width x height grid with all four walls closed on each cell."""
    return [[ALL_WALLS for _ in range(width)] for _ in range(height)]


def in_bounds(width: int, height: int, row: int, col: int) -> bool:
    """Return True when (row, col) lies within a width x height grid."""
    return 0 <= row < height and 0 <= col < width


def remove_wall(
    grid: Grid,
    cell_a: Cell,
    cell_b: Cell,
    direction: Direction,
) -> None:
    """Open the shared wall between two adjacent cells atomically."""
    r1, c1 = cell_a
    r2, c2 = cell_b
    grid[r1][c1] &= ~int(direction)
    grid[r2][c2] &= ~int(direction.opposite)


def playable_neighbors(
    width: int,
    height: int,
    blocked: Set[Cell],
    cell: Cell,
) -> List[Tuple[Direction, Cell]]:
    """Return in-bounds non-blocked neighbours with their directions."""
    row, col = cell
    result: List[Tuple[Direction, Cell]] = []
    for direction in Direction:
        dr, dc = direction.step
        nr, nc = row + dr, col + dc
        if in_bounds(width, height, nr, nc) and (nr, nc) not in blocked:
            result.append((direction, (nr, nc)))
    return result


def open_passages_count(grid: Grid, cell: Cell) -> int:
    """Return the number of open passages leaving cell."""
    row, col = cell
    return sum(
        1
        for direction in Direction
        if not (grid[row][col] & int(direction))
    )


def closed_playable_neighbors(
    grid: Grid,
    blocked: Set[Cell],
    cell: Cell,
) -> List[Tuple[Direction, Cell]]:
    """Return closed walls bordering a playable neighbour."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    row, col = cell
    candidates: List[Tuple[Direction, Cell]] = []
    for direction, nxt in playable_neighbors(width, height, blocked, cell):
        if grid[row][col] & int(direction):
            candidates.append((direction, nxt))
    return candidates


def is_square_fully_open(grid: Grid, top_row: int, left_col: int) -> bool:
    """Return True if a 3x3 block has all internal walls removed."""
    for dr in range(3):
        for dc in range(3):
            r, c = top_row + dr, left_col + dc
            if dc < 2 and (grid[r][c] & int(Direction.EAST)):
                return False
            if dr < 2 and (grid[r][c] & int(Direction.SOUTH)):
                return False
    return True


def creates_open_area(
    grid: Grid,
    cell_a: Cell,
    cell_b: Cell,
    direction: Direction,
) -> bool:
    """Return True if opening cell_a <-> cell_b creates a 3x3 open area."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    r1, c1 = cell_a
    r2, c2 = cell_b
    grid[r1][c1] &= ~int(direction)
    grid[r2][c2] &= ~int(direction.opposite)

    min_r = max(0, min(r1, r2) - 2)
    max_r = min(height - 3, max(r1, r2))
    min_c = max(0, min(c1, c2) - 2)
    max_c = min(width - 3, max(c1, c2))

    creates = False
    for top_r in range(min_r, max_r + 1):
        for left_c in range(min_c, max_c + 1):
            if is_square_fully_open(grid, top_r, left_c):
                creates = True
                break
        if creates:
            break

    grid[r1][c1] |= int(direction)
    grid[r2][c2] |= int(direction.opposite)
    return creates


def loop_count(grid: Grid, blocked: Set[Cell]) -> int:
    """Compute cyclomatic complexity (edges - nodes + 1) of the maze."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    playable = [
        (r, c)
        for r in range(height)
        for c in range(width)
        if (r, c) not in blocked
    ]
    edges = 0
    for row, col in playable:
        for direction in (Direction.EAST, Direction.SOUTH):
            if not (grid[row][col] & int(direction)):
                dr, dc = direction.step
                if in_bounds(width, height, row + dr, col + dc):
                    edges += 1
    return edges - len(playable) + 1
