"""Busca em largura (BFS) para alcançabilidade e menor caminho."""

from __future__ import annotations

from collections import deque
from typing import Dict, List, Set, Tuple

from mazegen.grid import (
    MOVE_OFFSETS,
    Cell,
    Coord,
    Direction,
    Grid,
    in_bounds,
)


def reachable_from(grid: Grid, start: Cell) -> Set[Cell]:
    """Retorna todas as células alcançáveis a partir de start."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    seen: Set[Cell] = {start}
    queue: deque[Cell] = deque([start])

    while queue:
        row, col = queue.popleft()
        for direction in Direction:
            if not (grid[row][col] & int(direction)):
                dr, dc = direction.step
                nxt = (row + dr, col + dc)
                if in_bounds(width, height, *nxt) and nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    return seen


def shortest_path(grid: Grid, start: Cell, target: Cell) -> str:
    """Calcula o menor caminho válido de start até target em texto NESW."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    queue: deque[Cell] = deque([start])
    parent: Dict[Cell, Tuple[Cell, Direction]] = {}
    seen: Set[Cell] = {start}

    while queue:
        curr = queue.popleft()
        if curr == target:
            break
        row, col = curr
        for direction in Direction:
            if not (grid[row][col] & int(direction)):
                dr, dc = direction.step
                nxt = (row + dr, col + dc)
                if in_bounds(width, height, *nxt) and nxt not in seen:
                    seen.add(nxt)
                    parent[nxt] = (curr, direction)
                    queue.append(nxt)

    if target not in parent and target != start:
        return ""

    letters: List[str] = []
    curr = target
    while curr != start:
        prev, direction = parent[curr]
        letters.append(direction.letter)
        curr = prev
    letters.reverse()
    return "".join(letters)


def path_to_coords(entry: Coord, path: str) -> List[Coord]:
    """Converte uma sequência NESW em coordenadas (x, y) ordenadas."""
    x, y = entry
    coords: List[Coord] = [(x, y)]
    letter_map = {direction.letter: direction for direction in Direction}
    for char in path:
        direction = letter_map.get(char)
        if direction is None:
            break
        dx, dy = MOVE_OFFSETS[direction]
        x += dx
        y += dy
        coords.append((x, y))
    return coords


def shortest_path_coords(
    grid: Grid,
    entry: Coord,
    exit_: Coord,
) -> List[Coord]:
    """Retorna as coordenadas (x, y) ordenadas ao longo do menor caminho."""
    start: Cell = (entry[1], entry[0])
    target: Cell = (exit_[1], exit_[0])
    return path_to_coords(entry, shortest_path(grid, start, target))
