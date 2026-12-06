"""Algoritmos de escavação de labirintos nos modos perfeito e braided."""

from __future__ import annotations

import random
from typing import List, Set

from mazegen.grid import (
    Cell,
    Grid,
    closed_playable_neighbors,
    creates_open_area,
    loop_count,
    open_passages_count,
    playable_neighbors,
    remove_wall,
)
from mazegen.solver import reachable_from


def carve_backtracker(
    grid: Grid,
    start: Cell,
    blocked: Set[Cell],
    rng: random.Random,
) -> None:
    """Escava uma árvore geradora usando DFS iterativo com pilha."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    visited: Set[Cell] = set(blocked)
    stack: List[Cell] = [start]
    visited.add(start)

    while stack:
        current = stack[-1]
        unvisited = [
            (direction, nxt)
            for direction, nxt in playable_neighbors(
                width, height, blocked, current
            )
            if nxt not in visited
        ]
        if unvisited:
            direction, nxt = rng.choice(unvisited)
            remove_wall(grid, current, nxt, direction)
            visited.add(nxt)
            stack.append(nxt)
        else:
            stack.pop()


def ensure_full_connectivity(
    grid: Grid,
    start: Cell,
    blocked: Set[Cell],
) -> None:
    """Conecta qualquer componente jogável desconexo à região de start."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    playable = {
        (r, c)
        for r in range(height)
        for c in range(width)
        if (r, c) not in blocked
    }
    while True:
        reachable = reachable_from(grid, start)
        missing = playable - reachable
        if not missing:
            break
        bridged = False
        for cell in sorted(missing):
            for direction, nxt in playable_neighbors(
                width, height, blocked, cell
            ):
                if nxt in reachable:
                    remove_wall(grid, cell, nxt, direction)
                    bridged = True
                    break
            if bridged:
                break
        if not bridged:
            break


def braid_and_add_loops(
    grid: Grid,
    blocked: Set[Cell],
    rng: random.Random,
    min_loops: int = 2,
) -> None:
    """Remove becos sem saída e garante ao menos min_loops sem áreas 3x3."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    playable = [
        (r, c)
        for r in range(height)
        for c in range(width)
        if (r, c) not in blocked
    ]
    rng.shuffle(playable)

    for cell in playable:
        if open_passages_count(grid, cell) != 1:
            continue
        candidates = closed_playable_neighbors(grid, blocked, cell)
        rng.shuffle(candidates)
        # Prioriza unir dois becos sem saída para reduzir dead-ends mais cedo.
        candidates.sort(
            key=lambda item: open_passages_count(grid, item[1]) != 1
        )
        for direction, nxt in candidates:
            if not creates_open_area(grid, cell, nxt, direction):
                remove_wall(grid, cell, nxt, direction)
                break

    if loop_count(grid, blocked) < min_loops:
        rng.shuffle(playable)
        for cell in playable:
            if loop_count(grid, blocked) >= min_loops:
                break
            candidates = closed_playable_neighbors(grid, blocked, cell)
            rng.shuffle(candidates)
            for direction, nxt in candidates:
                if not creates_open_area(grid, cell, nxt, direction):
                    remove_wall(grid, cell, nxt, direction)
                    break
