"""Testes unitários para o módulo mazegen.config."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from mazegen.config import ConfigError, parse_config


class TestConfigParser(unittest.TestCase):
    """Verifica parsing válido e validação semântica da configuração."""

    def _write_temp(self, content: str) -> str:
        """Grava um arquivo de configuração temporário e retorna o path."""
        handle = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        handle.write(content)
        handle.close()
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        return handle.name

    def test_valid_config_parses(self) -> None:
        """Chaves obrigatórias e opcionais válidas geram MazeConfig."""
        path = self._write_temp(
            "# Comentário de exemplo\n"
            "WIDTH=20\n"
            "HEIGHT=15\n"
            "ENTRY=0,0\n"
            "EXIT=19,14\n"
            "OUTPUT_FILE=maze.txt\n"
            "PERFECT=False\n"
            "SEED=42\n"
        )
        cfg = parse_config(path)
        self.assertEqual(cfg.width, 20)
        self.assertEqual(cfg.height, 15)
        self.assertEqual(cfg.entry, (0, 0))
        self.assertEqual(cfg.exit, (19, 14))
        self.assertEqual(cfg.output_file, "maze.txt")
        self.assertFalse(cfg.perfect)
        self.assertEqual(cfg.seed, 42)

    def test_missing_file_raises_config_error(self) -> None:
        """Caminho inexistente lança ConfigError."""
        with self.assertRaises(ConfigError):
            parse_config("/tmp/non_existent_a_maze_ing_cfg.txt")

    def test_missing_mandatory_key_raises(self) -> None:
        """Ausência da chave EXIT lança ConfigError."""
        path = self._write_temp(
            "WIDTH=10\nHEIGHT=10\nENTRY=0,0\n"
            "OUTPUT_FILE=out.txt\nPERFECT=True\n"
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_out_of_bounds_entry_raises(self) -> None:
        """Coordenadas fora dos limites da grade lançam ConfigError."""
        path = self._write_temp(
            "WIDTH=10\nHEIGHT=10\nENTRY=10,0\nEXIT=5,5\n"
            "OUTPUT_FILE=out.txt\nPERFECT=True\n"
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_same_entry_and_exit_raises(self) -> None:
        """Entrada e saída idênticas lançam ConfigError."""
        path = self._write_temp(
            "WIDTH=10\nHEIGHT=10\nENTRY=2,2\nEXIT=2,2\n"
            "OUTPUT_FILE=out.txt\nPERFECT=True\n"
        )
        with self.assertRaises(ConfigError):
            parse_config(path)


if __name__ == "__main__":
    unittest.main()
