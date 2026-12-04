"""Unit tests for mazegen.solver."""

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
    """Verify BFS reachability and shortest-path computation."""

    def test_shortest_path_prefers_shorter_branch(self) -> None:
        """BFS chooses the shortest route when multiple paths exist."""
        grid = create_closed_grid(3, 2)
        # Direct top route: (0,0) -> (0,1) -> (0,2) -> (1,2) [3 steps]
        remove_wall(grid, (0, 0), (0, 1), Direction.EAST)
        remove_wall(grid, (0, 1), (0, 2), Direction.EAST)
        remove_wall(grid, (0, 2), (1, 2), Direction.SOUTH)
        # Alternate bottom route: (0,0) -> (1,0) -> (1,1) -> (1,2) [3 steps]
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
        """Closed target cell produces an empty shortest path."""
        grid = create_closed_grid(2, 2)
        self.assertEqual(shortest_path(grid, (0, 0), (1, 1)), "")
        self.assertEqual(reachable_from(grid, (0, 0)), {(0, 0)})

    def test_path_to_coords_maps_directions(self) -> None:
        """NESW sequence converts accurately to (x, y) coordinates."""
        coords = path_to_coords((1, 1), "ESWN")
        self.assertEqual(coords, [(1, 1), (2, 1), (2, 2), (1, 2), (1, 1)])


if __name__ == "__main__":
    unittest.main()
