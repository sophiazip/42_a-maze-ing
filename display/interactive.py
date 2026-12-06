"""HUD interativo de terminal e loop de comandos do A-Maze-ing."""

from __future__ import annotations

from dataclasses import replace
import random
from typing import List, Optional, Tuple

from display.ascii_renderer import (
    ANSI_RESET,
    COLOR_ENTRY,
    COLOR_EXIT,
    PATTERN_COLORS,
    WALL_THEMES,
    render_ascii,
)
from mazegen.config import MazeConfig
from mazegen.generator import MazeGenerator
from mazegen.grid import Coord

ANSI_BOLD = "\033[1m"
ANSI_DIM = "\033[2m"
ANSI_CLEAR = "\033[2J\033[H"


def _format_hud(
    config: MazeConfig,
    steps: int,
    wall_idx: int,
) -> str:
    """Monta o cabeçalho de uma linha com o resumo do estado atual."""
    theme_name, wall_ansi, _ = WALL_THEMES[wall_idx % len(WALL_THEMES)]
    mode_label = "PERFECT" if config.perfect else "BRAIDED"
    seed_label = str(config.seed) if config.seed is not None else "rand"
    return (
        f"{ANSI_BOLD}{wall_ansi}A-MAZE-ING{ANSI_RESET}  "
        f"{ANSI_DIM}|{ANSI_RESET} {config.width}x{config.height} "
        f"{ANSI_DIM}|{ANSI_RESET} {mode_label} "
        f"{ANSI_DIM}|{ANSI_RESET} seed:{seed_label} "
        f"{ANSI_DIM}|{ANSI_RESET} path:{steps} "
        f"{ANSI_DIM}|{ANSI_RESET} {theme_name}"
    )


def _format_controls() -> str:
    """Monta o rodapé com legenda e atalhos de teclado."""
    return (
        f"\n{COLOR_ENTRY}\u25c6 Entry{ANSI_RESET}  "
        f"{COLOR_EXIT}\u2605 Exit{ANSI_RESET}  "
        f"{ANSI_DIM}[1/r] Regen  [2/p] Path  [3/c] Theme  "
        f"[t] 42  [4/q] Quit{ANSI_RESET}"
    )


def _regenerate(config: MazeConfig) -> Tuple[MazeConfig, MazeGenerator]:
    """Cria um novo labirinto com semente aleatória e salva a saída."""
    new_seed: Optional[int] = random.randrange(1_000_000)
    next_config = replace(config, seed=new_seed)
    next_gen = MazeGenerator(next_config)
    next_gen.generate()
    next_gen.write_output(next_config.output_file)
    return next_config, next_gen


def run_ascii_loop(
    config: MazeConfig,
    generator: MazeGenerator,
    clear_screen: bool = True,
) -> None:
    """Executa o loop interativo de visualização e comandos no terminal."""
    show_path = False
    wall_idx = 0
    pattern_idx = 0
    current_config = config
    current_gen = generator
    cached_coords: List[Coord] = current_gen.shortest_path_coords()
    cached_steps = max(0, len(cached_coords) - 1)

    while True:
        if clear_screen:
            print(ANSI_CLEAR, end="")

        print(_format_hud(current_config, cached_steps, wall_idx))
        print(
            render_ascii(
                current_gen,
                show_path=show_path,
                wall_color_idx=wall_idx,
                pattern_color_idx=pattern_idx,
                path_coords=cached_coords,
            )
        )
        print(_format_controls())

        try:
            choice = input("Choice: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if choice in {"1", "r"}:
            current_config, current_gen = _regenerate(current_config)
            cached_coords = current_gen.shortest_path_coords()
            cached_steps = max(0, len(cached_coords) - 1)
        elif choice in {"2", "p"}:
            show_path = not show_path
        elif choice in {"3", "c"}:
            wall_idx = (wall_idx + 1) % len(WALL_THEMES)
        elif choice == "t":
            pattern_idx = (pattern_idx + 1) % len(PATTERN_COLORS)
        elif choice in {"4", "q"}:
            break
