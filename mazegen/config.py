"""Parser e validador do arquivo de configuração do A-Maze-ing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from mazegen.grid import validate_dimensions

MANDATORY_KEYS = frozenset({
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
})

OPTIONAL_KEYS = frozenset({"SEED"})


class ConfigError(Exception):
    """Exceção lançada quando o arquivo de configuração é inválido."""


@dataclass(frozen=True)
class MazeConfig:
    """Configuração validada de geração e exibição do labirinto.

    Attributes:
        width: Largura do labirinto em células.
        height: Altura do labirinto em células.
        entry: Coordenadas da entrada no formato (x, y).
        exit: Coordenadas da saída no formato (x, y).
        output_file: Caminho do arquivo onde o labirinto será salvo.
        perfect: True para labirinto perfeito, False para modo com loops.
        seed: Semente inteira opcional para reprodutibilidade.
    """

    width: int
    height: int
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int] = None


def _parse_int(raw: str, key: str) -> int:
    """Converte o valor bruto de uma chave de configuração para inteiro."""
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(
            f"Invalid integer for {key}: {raw!r}."
        ) from exc


def _parse_bool(raw: str, key: str) -> bool:
    """Converte o valor bruto de uma chave de configuração para booleano."""
    lowered = raw.strip().lower()
    if lowered in {"true", "1", "yes"}:
        return True
    if lowered in {"false", "0", "no"}:
        return False
    raise ConfigError(
        f"Invalid boolean for {key}: {raw!r} (expected True or False)."
    )


def _parse_coords(raw: str, key: str) -> Tuple[int, int]:
    """Converte um par de coordenadas 'x,y' para uma tupla de inteiros."""
    parts = [part.strip() for part in raw.split(",")]
    if len(parts) != 2:
        raise ConfigError(
            f"Invalid coordinates for {key}: {raw!r} (expected x,y)."
        )
    try:
        return int(parts[0]), int(parts[1])
    except ValueError as exc:
        raise ConfigError(
            f"Non-integer coordinates for {key}: {raw!r}."
        ) from exc


def _read_raw_pairs(path: str) -> Dict[str, str]:
    """Lê os pares brutos CHAVE=VALOR do arquivo de configuração."""
    pairs: Dict[str, str] = {}
    try:
        with open(path, encoding="utf-8") as stream:
            for line_num, raw_line in enumerate(stream, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ConfigError(
                        f"Line {line_num}: expected KEY=VALUE, got {line!r}."
                    )
                key, value = line.split("=", 1)
                key = key.strip().upper()
                value = value.strip()
                if not key:
                    raise ConfigError(
                        f"Line {line_num}: empty key before '='."
                    )
                if key not in MANDATORY_KEYS and key not in OPTIONAL_KEYS:
                    raise ConfigError(
                        f"Line {line_num}: unknown configuration key {key!r}."
                    )
                if key in pairs:
                    raise ConfigError(
                        f"Line {line_num}: duplicate key {key!r}."
                    )
                pairs[key] = value
    except OSError as exc:
        raise ConfigError(
            f"Could not read configuration file {path!r}: {exc.strerror}."
        ) from exc
    return pairs


def _validate_bounds(
    width: int,
    height: int,
    entry: Tuple[int, int],
    exit_: Tuple[int, int],
    output_file: str,
) -> None:
    """Valida restrições semânticas de dimensões, coordenadas e caminho."""
    try:
        validate_dimensions(width, height, entry, exit_)
    except ValueError as exc:
        raise ConfigError(str(exc)) from exc
    if not output_file:
        raise ConfigError("OUTPUT_FILE cannot be empty.")


def parse_config(path: str) -> MazeConfig:
    """Lê e valida um arquivo de configuração de labirinto.

    Args:
        path: Caminho para o arquivo de configuração.

    Returns:
        Uma instância validada de MazeConfig.

    Raises:
        ConfigError: Se o arquivo não puder ser lido ou tiver erros.
    """
    pairs = _read_raw_pairs(path)
    missing = sorted(MANDATORY_KEYS - pairs.keys())
    if missing:
        raise ConfigError(
            f"Missing mandatory configuration keys: {', '.join(missing)}."
        )

    width = _parse_int(pairs["WIDTH"], "WIDTH")
    height = _parse_int(pairs["HEIGHT"], "HEIGHT")
    entry = _parse_coords(pairs["ENTRY"], "ENTRY")
    exit_ = _parse_coords(pairs["EXIT"], "EXIT")
    output_file = pairs["OUTPUT_FILE"]
    perfect = _parse_bool(pairs["PERFECT"], "PERFECT")

    _validate_bounds(width, height, entry, exit_, output_file)

    seed: Optional[int] = None
    if "SEED" in pairs and pairs["SEED"].lower() not in {"", "none"}:
        seed = _parse_int(pairs["SEED"], "SEED")

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
    )
