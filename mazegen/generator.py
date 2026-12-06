"""Fachada reutilizável do gerador de labirintos A-Maze-ing."""

from __future__ import annotations

import random
from typing import List, Optional, Set

from mazegen.algorithms import (
    braid_and_add_loops,
    carve_backtracker,
    ensure_full_connectivity,
)
from mazegen.config import MazeConfig
from mazegen.grid import (
    Cell,
    Coord,
    Grid,
    create_closed_grid,
    validate_dimensions,
)
from mazegen.pattern import compute_pattern_cells
from mazegen.serializer import to_hex_rows, write_maze_output
from mazegen.solver import shortest_path, shortest_path_coords


class MazeGenerator:
    """Gerador configurável de labirintos nos modos perfeito e braided.

    Pode ser instanciado a partir de um objeto :class:`MazeConfig` ou por
    parâmetros nomeados para reutilização direta em projetos externos.
    """

    def __init__(
        self,
        config: Optional[MazeConfig] = None,
        *,
        width: int = 20,
        height: int = 15,
        entry: Coord = (0, 0),
        exit: Coord = (19, 14),
        perfect: bool = True,
        seed: Optional[int] = None,
    ) -> None:
        """Inicializa a grade do labirinto e reserva o padrão '42'."""
        if config is not None:
            self.width = config.width
            self.height = config.height
            self.entry = config.entry
            self.exit = config.exit
            self.perfect = config.perfect
            self.seed = config.seed
        else:
            self.width = width
            self.height = height
            self.entry = entry
            self.exit = exit
            self.perfect = perfect
            self.seed = seed

        validate_dimensions(self.width, self.height, self.entry, self.exit)
        self._rng = random.Random(self.seed)
        self.grid: Grid = create_closed_grid(self.width, self.height)
        blocked, warning = compute_pattern_cells(
            self.width, self.height, self.entry_cell, self.exit_cell
        )
        self.blocked_cells: Set[Cell] = blocked
        self.pattern_warning: Optional[str] = warning
        self._generated = False

    @property
    def entry_cell(self) -> Cell:
        """Retorna a posição da entrada no formato interno (linha, coluna)."""
        return (self.entry[1], self.entry[0])

    @property
    def exit_cell(self) -> Cell:
        """Retorna a posição da saída no formato interno (linha, coluna)."""
        return (self.exit[1], self.exit[0])

    def generate(self) -> None:
        """Gera o labirinto usando recursive backtracker iterativo."""
        self.grid = create_closed_grid(self.width, self.height)
        carve_backtracker(
            self.grid, self.entry_cell, self.blocked_cells, self._rng
        )
        ensure_full_connectivity(
            self.grid, self.entry_cell, self.blocked_cells
        )
        if not self.perfect:
            braid_and_add_loops(self.grid, self.blocked_cells, self._rng)
        self._generated = True

    def shortest_path(self) -> str:
        """Calcula o menor caminho da entrada até a saída em texto NESW."""
        return shortest_path(self.grid, self.entry_cell, self.exit_cell)

    def shortest_path_coords(self) -> List[Coord]:
        """Retorna as coordenadas (x, y) ordenadas do menor caminho."""
        return shortest_path_coords(self.grid, self.entry, self.exit)

    def to_hex_rows(self) -> List[str]:
        """Serializa a grade em linhas hexadecimais maiúsculas."""
        return to_hex_rows(self.grid)

    def write_output(self, filepath: str, path: Optional[str] = None) -> None:
        """Grava a grade hex, coordenadas e menor caminho em arquivo."""
        route = self.shortest_path() if path is None else path
        write_maze_output(filepath, self.grid, self.entry, self.exit, route)
