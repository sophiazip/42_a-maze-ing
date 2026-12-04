"""Unit tests for the decoupled terminal ASCII renderer."""

from __future__ import annotations

import unittest

from display.ascii_renderer import render_ascii
from mazegen.generator import MazeGenerator


class TestAsciiRenderer(unittest.TestCase):
    """Verify ASCII rendering dimensions and shortest-path toggle."""

    def test_ascii_render_dimensions_and_path(self) -> None:
        """ASCII canvas has 2*height + 1 lines and toggles path markers."""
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
        """Passing precomputed path coordinates produces identical output."""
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
