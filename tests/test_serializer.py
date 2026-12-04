"""Unit tests for mazegen.serializer."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from mazegen.grid import Direction, create_closed_grid, remove_wall
from mazegen.serializer import (
    format_maze_output,
    to_hex_rows,
    write_maze_output,
)


class TestMazeSerializer(unittest.TestCase):
    """Verify hexadecimal encoding and output file formatting."""

    def test_to_hex_rows_and_format(self) -> None:
        """Open passages clear bits and serialize as uppercase hex rows."""
        grid = create_closed_grid(2, 1)
        remove_wall(grid, (0, 0), (0, 1), Direction.EAST)
        # Cell (0,0) lost EAST(2) -> 15 - 2 = 13 (D)
        # Cell (0,1) lost WEST(8) -> 15 - 8 = 7  (7)
        self.assertEqual(to_hex_rows(grid), ["D7"])

        text = format_maze_output(grid, (0, 0), (1, 0), "E")
        self.assertEqual(text, "D7\n\n0,0\n1,0\nE\n")

    def test_write_maze_output_creates_file(self) -> None:
        """write_maze_output persists the exact formatted payload to disk."""
        grid = create_closed_grid(2, 1)
        remove_wall(grid, (0, 0), (0, 1), Direction.EAST)
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "maze.txt"
            write_maze_output(str(target), grid, (0, 0), (1, 0), "E")
            self.assertEqual(
                target.read_text(encoding="utf-8"),
                "D7\n\n0,0\n1,0\nE\n",
            )


if __name__ == "__main__":
    unittest.main()
