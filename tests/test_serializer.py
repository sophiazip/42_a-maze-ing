"""Testes unitários para o módulo mazegen.serializer."""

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
    """Verifica codificação hexadecimal e escrita do arquivo de saída."""

    def test_to_hex_rows_and_format(self) -> None:
        """Passagens abertas zeram bits e serializam em hex maiúsculo."""
        grid = create_closed_grid(2, 1)
        remove_wall(grid, (0, 0), (0, 1), Direction.EAST)
        # Célula (0,0) sem EAST(2) -> 15 - 2 = 13 (D)
        # Célula (0,1) sem WEST(8) -> 15 - 8 = 7  (7)
        self.assertEqual(to_hex_rows(grid), ["D7"])

        text = format_maze_output(grid, (0, 0), (1, 0), "E")
        self.assertEqual(text, "D7\n\n0,0\n1,0\nE\n")

    def test_write_maze_output_creates_file(self) -> None:
        """write_maze_output grava o conteúdo formatado exato em disco."""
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
