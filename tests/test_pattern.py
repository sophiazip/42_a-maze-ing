"""Testes unitários para o módulo mazegen.pattern."""

from __future__ import annotations

import unittest

from mazegen.pattern import PATTERN_42, compute_pattern_cells


class TestPattern42(unittest.TestCase):
    """Verifica posicionamento e omissão do padrão centralizado '42'."""

    def test_pattern_placed_on_large_grid(self) -> None:
        """Grade grande o suficiente posiciona todas as células do '42'."""
        expected_count = sum(sum(row) for row in PATTERN_42)
        cells, warning = compute_pattern_cells(20, 15, (0, 0), (14, 19))
        self.assertEqual(len(cells), expected_count)
        self.assertIsNone(warning)

    def test_pattern_omitted_when_grid_too_small(self) -> None:
        """Grade pequena omite o padrão e retorna aviso descritivo."""
        cells, warning = compute_pattern_cells(5, 5, (0, 0), (4, 4))
        self.assertEqual(cells, set())
        self.assertIsNotNone(warning)

    def test_pattern_omitted_when_entry_overlaps(self) -> None:
        """Entrada sobreposta ao '42' omite o padrão com aviso."""
        cells, _ = compute_pattern_cells(20, 15, (0, 0), (14, 19))
        overlapping = next(iter(cells))
        omitted_cells, warning = compute_pattern_cells(
            20, 15, overlapping, (14, 19)
        )
        self.assertEqual(omitted_cells, set())
        self.assertIsNotNone(warning)


if __name__ == "__main__":
    unittest.main()
