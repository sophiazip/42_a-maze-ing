"""Testes unitários para o renderizador ASCII desacoplado."""

from __future__ import annotations

import unittest

from display.ascii_renderer import render_ascii
from mazegen.generator import MazeGenerator


class TestAsciiRenderer(unittest.TestCase):
    """Verifica dimensões da renderização ASCII e alternância do caminho."""

    def test_ascii_render_dimensions_and_path(self) -> None:
        """Canvas ASCII tem 2*height + 1 linhas e alterna marcadores."""
        gen = MazeGenerator(
            width=12,
            height=10,
            entry=(0, 0),
            exit=(11, 9),
            perfect=True,
            seed=42,
        )
        gen.generate()
        rendered_no_path = render_ascii(gen, show_path=False)
        rendered_with_path = render_ascii(gen, show_path=True)
        self.assertEqual(len(rendered_no_path.splitlines()), 2 * 10 + 1)
        self.assertNotEqual(rendered_no_path, rendered_with_path)

    def test_precomputed_path_coords_matches_default(self) -> None:
        """Passar coordenadas pré-calculadas gera saída idêntica."""
        gen = MazeGenerator(
            width=12,
            height=10,
            entry=(0, 0),
            exit=(11, 9),
            perfect=True,
            seed=42,
        )
        gen.generate()
        coords = gen.shortest_path_coords()
        self.assertEqual(
            render_ascii(gen, show_path=True),
            render_ascii(gen, show_path=True, path_coords=coords),
        )


if __name__ == "__main__":
    unittest.main()
