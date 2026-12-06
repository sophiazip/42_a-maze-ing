"""Testes unitários para o módulo mazegen.solver."""

from __future__ import annotations

import unittest

from mazegen.grid import Direction, create_closed_grid, remove_wall
from mazegen.solver import (
    path_to_coords,
    reachable_from,
    shortest_path,
    shortest_path_coords,
)


class TestMazeSolver(unittest.TestCase):
    """Verifica alcançabilidade e cálculo do menor caminho por BFS."""

    def test_shortest_path_prefers_shorter_branch(self) -> None:
        """BFS escolhe a rota mais curta quando existem múltiplos ramos."""
        grid = create_closed_grid(3, 2)
        # Rota superior: (0,0) -> (0,1) -> (0,2) -> (1,2) [3 passos]
        remove_wall(grid, (0, 0), (0, 1), Direction.EAST)
        remove_wall(grid, (0, 1), (0, 2), Direction.EAST)
        remove_wall(grid, (0, 2), (1, 2), Direction.SOUTH)
        # Rota inferior alternativa: (0,0) -> (1,0) -> (1,1) -> (1,2)
        remove_wall(grid, (0, 0), (1, 0), Direction.SOUTH)
        remove_wall(grid, (1, 0), (1, 1), Direction.EAST)
        remove_wall(grid, (1, 1), (1, 2), Direction.EAST)

        path = shortest_path(grid, (0, 0), (1, 2))
        self.assertEqual(len(path), 3)
        coords = shortest_path_coords(grid, (0, 0), (2, 1))
        self.assertEqual(coords[0], (0, 0))
        self.assertEqual(coords[-1], (2, 1))
        self.assertEqual(len(coords), 4)

    def test_unreachable_returns_empty_string(self) -> None:
        """Célula de destino isolada retorna caminho vazio."""
        grid = create_closed_grid(2, 2)
        self.assertEqual(shortest_path(grid, (0, 0), (1, 1)), "")
        self.assertEqual(reachable_from(grid, (0, 0)), {(0, 0)})

    def test_path_to_coords_maps_directions(self) -> None:
        """Sequência NESW é convertida corretamente em coordenadas (x, y)."""
        coords = path_to_coords((1, 1), "ESWN")
        self.assertEqual(coords, [(1, 1), (2, 1), (2, 2), (1, 2), (1, 1)])


if __name__ == "__main__":
    unittest.main()
