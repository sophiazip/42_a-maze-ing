"""Ponto de entrada CLI principal do projeto A-Maze-ing."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from display import run_ascii_loop
from mazegen.config import ConfigError, parse_config
from mazegen.generator import MazeGenerator


def _build_parser() -> argparse.ArgumentParser:
    """Cria o parser de argumentos de linha de comando."""
    parser = argparse.ArgumentParser(
        prog="a_maze_ing.py",
        description="Gera, resolve e exibe um labirinto a partir de config.",
    )
    parser.add_argument(
        "config",
        help="Caminho do arquivo de configuração (ex.: config.txt).",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Processa argumentos, gera o labirinto, salva saída e abre a UI."""
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1

    try:
        config = parse_config(args.config)
        generator = MazeGenerator(config)
        if generator.pattern_warning is not None:
            print(generator.pattern_warning, file=sys.stderr)
        generator.generate()
        generator.write_output(config.output_file)
    except (ConfigError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    try:
        run_ascii_loop(config, generator)
    except Exception as exc:
        print(f"Display error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
