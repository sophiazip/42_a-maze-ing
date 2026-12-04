"""Unit tests for mazegen.pattern."""

from __future__ import annotations

import unittest

from mazegen.pattern import PATTERN_42, compute_pattern_cells


class TestPattern42(unittest.TestCase):
    """Verify centered '42' pattern placement and omission conditions."""

    def test_pattern_placed_on_large_grid(self) -> None:
        """Sufficiently large grid places all active '42' cells."""
        expected_count = sum(sum(row) for row in PATTERN_42)
        cells, warning = compute_pattern_cells(20, 15, (0, 0), (14, 19))
        self.assertEqual(len(cells), expected_count)
        self.assertIsNone(warning)

    def test_pattern_omitted_when_grid_too_small(self) -> None:
        """Small grid omits pattern and returns a descriptive notice."""
        cells, warning = compute_pattern_cells(5, 5, (0, 0), (4, 4))
        self.assertEqual(cells, set())
        self.assertIsNotNone(warning)

    def test_pattern_omitted_when_entry_overlaps(self) -> None:
        """Entry overlapping a '42' cell omits the pattern with a notice."""
        cells, _ = compute_pattern_cells(20, 15, (0, 0), (14, 19))
        overlapping = next(iter(cells))
        omitted_cells, warning = compute_pattern_cells(
            20, 15, overlapping, (14, 19)
        )
        self.assertEqual(omitted_cells, set())
        self.assertIsNotNone(warning)


if __name__ == "__main__":
    unittest.main()
