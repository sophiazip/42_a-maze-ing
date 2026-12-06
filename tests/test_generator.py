"""Testes unitários para mazegen.generator e invariantes de geração."""

from __future__ import annotations

import unittest

from mazegen.generator import MazeGenerator
from mazegen.grid import (
    ALL_WALLS,
    DIRECTION_STEPS,
    Direction,
    is_square_fully_open,
    loop_count,
)


class TestMazeGenerator(unittest.TestCase):
    """Verifica coerência de paredes, modos, seed e conectividade."""

    def _assert_coherent(self, gen: MazeGenerator) -> None:
        """Garante que toda parede compartilhada concorde nos dois lados."""
        for r in range(gen.height):
            for c in range(gen.width):
                mask = gen.grid[r][c]
                for direction in Direction:
                    dr, dc = direction.step
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < gen.height and 0 <= nc < gen.width:
                        n_mask = gen.grid[nr][nc]
                        self.assertEqual(
                            bool(mask & int(direction)),
                            bool(n_mask & int(direction.opposite)),
                        )

    def _assert_no_3x3_open(self, gen: MazeGenerator) -> None:
        """Garante ausência de qualquer subgrade 3x3 totalmente aberta."""
        for r in range(gen.height - 2):
            for c in range(gen.width - 2):
                self.assertFalse(is_square_fully_open(gen.grid, r, c))

    def _trace_path(self, gen: MazeGenerator, path: str) -> None:
        """Verifica que cada passo cruza parede aberta até a saída."""
        letter_to_dir = {d.letter: d for d in Direction}
        row, col = gen.entry_cell
        for char in path:
            direction = letter_to_dir[char]
            self.assertFalse(gen.grid[row][col] & int(direction))
            dr, dc = DIRECTION_STEPS[direction]
            row += dr
            col += dc
        self.assertEqual((row, col), gen.exit_cell)

    def test_seed_reproducibility(self) -> None:
        """Sementes iguais produzem grades hex e caminhos idênticos."""
        g1 = MazeGenerator(width=15, height=12, exit=(14, 11), seed=1234)
        g2 = MazeGenerator(width=15, height=12, exit=(14, 11), seed=1234)
        g1.generate()
        g2.generate()
        self.assertEqual(g1.to_hex_rows(), g2.to_hex_rows())
        self.assertEqual(g1.shortest_path(), g2.shortest_path())

    def test_perfect_mode_is_spanning_tree(self) -> None:
        """Modo perfeito gera zero loops, paredes coerentes e caminho."""
        gen = MazeGenerator(
            width=20,
            height=15,
            entry=(0, 0),
            exit=(19, 14),
            perfect=True,
            seed=99,
        )
        gen.generate()
        self._assert_coherent(gen)
        self._assert_no_3x3_open(gen)
        self.assertEqual(loop_count(gen.grid, gen.blocked_cells), 0)
        path = gen.shortest_path()
        self.assertTrue(len(path) > 0)
        self._trace_path(gen, path)

    def test_braided_mode_has_loops_and_no_3x3(self) -> None:
        """Modo não perfeito cria loops sem gerar áreas abertas 3x3."""
        gen = MazeGenerator(
            width=20,
            height=15,
            entry=(0, 0),
            exit=(19, 14),
            perfect=False,
            seed=99,
        )
        gen.generate()
        self._assert_coherent(gen)
        self._assert_no_3x3_open(gen)
        self.assertGreaterEqual(loop_count(gen.grid, gen.blocked_cells), 2)
        path = gen.shortest_path()
        self.assertTrue(len(path) > 0)
        self._trace_path(gen, path)

    def test_pattern_42_cells_remain_fully_closed(self) -> None:
        """Células reservadas do '42' mantêm todas as paredes fechadas."""
        gen = MazeGenerator(width=20, height=15, exit=(19, 14), seed=7)
        gen.generate()
        self.assertTrue(len(gen.blocked_cells) > 0)
        self.assertIsNone(gen.pattern_warning)
        for r, c in gen.blocked_cells:
            self.assertEqual(gen.grid[r][c], ALL_WALLS)


if __name__ == "__main__":
    unittest.main()
