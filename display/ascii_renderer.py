"""Renderizador ANSI puro com caracteres Unicode box-drawing."""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Set, Tuple

from mazegen.generator import MazeGenerator
from mazegen.grid import Coord, Direction

ANSI_RESET = "\033[0m"

# (nome, ansi_parede, ansi_caminho)
WALL_THEMES: Tuple[Tuple[str, str, str], ...] = (
    ("Emerald", "\033[92m", "\033[96m"),
    ("Nordic", "\033[97m", "\033[94m"),
    ("Amber", "\033[93m", "\033[96m"),
    ("Synth", "\033[95m", "\033[92m"),
    ("Ocean", "\033[96m", "\033[93m"),
    ("Crimson", "\033[91m", "\033[97m"),
)

PATTERN_COLORS: Tuple[Tuple[str, str], ...] = (
    ("Slate", "\033[90m"),
    ("Teal", "\033[36m"),
    ("Gold", "\033[33m"),
    ("Violet", "\033[35m"),
)

COLOR_ENTRY = "\033[92;1m"
COLOR_EXIT = "\033[91;1m"

# Máscara do vértice: 1=Cima, 2=Direita, 4=Baixo, 8=Esquerda
JUNCTION_GLYPHS: Dict[int, str] = {
    0: " ",
    1: "\u2579",   # ╹
    2: "\u257a",   # ╺
    3: "\u2517",   # ┗
    4: "\u257b",   # ╻
    5: "\u2503",   # ┃
    6: "\u250f",   # ┏
    7: "\u2523",   # ┣
    8: "\u2578",   # ╸
    9: "\u251b",   # ┛
    10: "\u2501",  # ━
    11: "\u253b",  # ┻
    12: "\u2513",  # ┓
    13: "\u252b",  # ┫
    14: "\u2533",  # ┳
    15: "\u254b",  # ╋
}

H_WALL = "\u2501\u2501\u2501"
V_WALL = "\u2503"
PATTERN_FILL = "\u2593\u2593\u2593"
ENTRY_GLYPH = " \u25c6 "
EXIT_GLYPH = " \u2605 "
PATH_DOT = " \u2022 "
PATH_BRIDGE_H = "\u2022"
PATH_BRIDGE_V = " \u2022 "


def _has_horizontal_wall(gen: MazeGenerator, vr: int, col: int) -> bool:
    """Retorna True se houver parede horizontal acima de (vr, col)."""
    if vr == 0:
        return bool(gen.grid[0][col] & int(Direction.NORTH))
    if vr == gen.height:
        return bool(gen.grid[gen.height - 1][col] & int(Direction.SOUTH))
    return bool(gen.grid[vr][col] & int(Direction.NORTH))


def _has_vertical_wall(gen: MazeGenerator, row: int, vc: int) -> bool:
    """Retorna True se houver parede vertical à esquerda de (row, vc)."""
    if vc == 0:
        return bool(gen.grid[row][0] & int(Direction.WEST))
    if vc == gen.width:
        return bool(gen.grid[row][gen.width - 1] & int(Direction.EAST))
    return bool(gen.grid[row][vc] & int(Direction.WEST))


def _vertex_glyph(gen: MazeGenerator, vr: int, vc: int) -> str:
    """Calcula o glifo box-drawing exato da junção no vértice (vr, vc)."""
    mask = 0
    if vr > 0 and _has_vertical_wall(gen, vr - 1, vc):
        mask |= 1
    if vc < gen.width and _has_horizontal_wall(gen, vr, vc):
        mask |= 2
    if vr < gen.height and _has_vertical_wall(gen, vr, vc):
        mask |= 4
    if vc > 0 and _has_horizontal_wall(gen, vr, vc - 1):
        mask |= 8
    return JUNCTION_GLYPHS[mask]


def _render_horizontal_border(
    gen: MazeGenerator,
    vr: int,
    wall_ansi: str,
    path_ansi: str,
    path_set: Set[Tuple[int, int]],
    show_path: bool,
) -> str:
    """Renderiza a linha de vértices vr e segmentos horizontais."""
    parts: List[str] = []
    for vc in range(gen.width + 1):
        parts.append(f"{wall_ansi}{_vertex_glyph(gen, vr, vc)}{ANSI_RESET}")
        if vc < gen.width:
            if _has_horizontal_wall(gen, vr, vc):
                parts.append(f"{wall_ansi}{H_WALL}{ANSI_RESET}")
            elif (
                show_path
                and 0 < vr < gen.height
                and (vr - 1, vc) in path_set
                and (vr, vc) in path_set
            ):
                parts.append(f"{path_ansi}{PATH_BRIDGE_V}{ANSI_RESET}")
            else:
                parts.append("   ")
    return "".join(parts)


def _render_cell_row(
    gen: MazeGenerator,
    row: int,
    wall_ansi: str,
    path_ansi: str,
    pattern_ansi: str,
    path_set: Set[Tuple[int, int]],
    show_path: bool,
) -> str:
    """Renderiza a linha de células com paredes, entrada, saída e '42'."""
    parts: List[str] = []
    entry_rc = gen.entry_cell
    exit_rc = gen.exit_cell

    for vc in range(gen.width + 1):
        if _has_vertical_wall(gen, row, vc):
            parts.append(f"{wall_ansi}{V_WALL}{ANSI_RESET}")
        elif (
            show_path
            and 0 < vc < gen.width
            and (row, vc - 1) in path_set
            and (row, vc) in path_set
        ):
            parts.append(f"{path_ansi}{PATH_BRIDGE_H}{ANSI_RESET}")
        else:
            parts.append(" ")

        if vc < gen.width:
            rc = (row, vc)
            if rc == entry_rc:
                parts.append(f"{COLOR_ENTRY}{ENTRY_GLYPH}{ANSI_RESET}")
            elif rc == exit_rc:
                parts.append(f"{COLOR_EXIT}{EXIT_GLYPH}{ANSI_RESET}")
            elif rc in gen.blocked_cells:
                parts.append(f"{pattern_ansi}{PATTERN_FILL}{ANSI_RESET}")
            elif show_path and rc in path_set:
                parts.append(f"{path_ansi}{PATH_DOT}{ANSI_RESET}")
            else:
                parts.append("   ")
    return "".join(parts)


def render_ascii(
    generator: MazeGenerator,
    *,
    show_path: bool = False,
    wall_color_idx: int = 0,
    pattern_color_idx: int = 0,
    path_coords: Optional[Sequence[Coord]] = None,
) -> str:
    """Renderiza o labirinto usando paredes contínuas Unicode box-drawing.

    Args:
        generator: Instância já gerada de MazeGenerator.
        show_path: Define se o menor caminho será destacado.
        wall_color_idx: Índice do tema em WALL_THEMES.
        pattern_color_idx: Índice da cor em PATTERN_COLORS.
        path_coords: Coordenadas (x, y) pré-calculadas do menor caminho.

    Returns:
        String ANSI multilinha pronta para impressão no terminal.
    """
    _name, wall_ansi, path_ansi = WALL_THEMES[
        wall_color_idx % len(WALL_THEMES)
    ]
    pattern_ansi = PATTERN_COLORS[
        pattern_color_idx % len(PATTERN_COLORS)
    ][1]

    path_set: Set[Tuple[int, int]] = set()
    if show_path:
        coords = (
            path_coords
            if path_coords is not None
            else generator.shortest_path_coords()
        )
        path_set = {(y, x) for x, y in coords}

    lines: List[str] = []
    for r in range(generator.height):
        lines.append(
            _render_horizontal_border(
                generator, r, wall_ansi, path_ansi, path_set, show_path
            )
        )
        lines.append(
            _render_cell_row(
                generator,
                r,
                wall_ansi,
                path_ansi,
                pattern_ansi,
                path_set,
                show_path,
            )
        )
    lines.append(
        _render_horizontal_border(
            generator,
            generator.height,
            wall_ansi,
            path_ansi,
            path_set,
            show_path,
        )
    )
    return "\n".join(lines)
