"""Cálculo do padrão centralizado de obstáculos '42' do A-Maze-ing."""

from __future__ import annotations

from typing import Optional, Set, Tuple

from mazegen.grid import Cell

PATTERN_42: Tuple[Tuple[int, ...], ...] = (
    (1, 0, 1, 0, 1, 1, 1),
    (1, 0, 1, 0, 0, 0, 1),
    (1, 1, 1, 0, 1, 1, 1),
    (0, 0, 1, 0, 1, 0, 0),
    (0, 0, 1, 0, 1, 1, 1),
)


def compute_pattern_cells(
    width: int,
    height: int,
    entry_cell: Cell,
    exit_cell: Cell,
) -> Tuple[Set[Cell], Optional[str]]:
    """Calcula as células do padrão '42' e um aviso opcional de omissão.

    Args:
        width: Largura do labirinto em células.
        height: Altura do labirinto em células.
        entry_cell: Posição da entrada como (linha, coluna).
        exit_cell: Posição da saída como (linha, coluna).

    Returns:
        Uma tupla (blocked_cells, warning_message). Quando a grade é
        pequena demais ou há sobreposição com entrada/saída, retorna
        conjunto vazio e a mensagem explicativa.
    """
    pat_h = len(PATTERN_42)
    pat_w = len(PATTERN_42[0])
    if height < pat_h + 2 or width < pat_w + 2:
        warning = (
            f"Notice: maze size ({width}x{height}) is too small "
            "for the '42' pattern; pattern omitted."
        )
        return set(), warning

    top = (height - pat_h) // 2
    left = (width - pat_w) // 2
    cells: Set[Cell] = set()
    for r_off, pat_row in enumerate(PATTERN_42):
        for c_off, bit in enumerate(pat_row):
            if bit:
                cells.add((top + r_off, left + c_off))

    if entry_cell in cells or exit_cell in cells:
        warning = (
            "Notice: entry or exit overlaps the centered '42' pattern; "
            "pattern omitted."
        )
        return set(), warning

    return cells, None
