"""Контрольные примеры спецификации и проверка парсера."""

from pathlib import Path
import unittest

from src.assembler import parse_instruction, parse_program


SPEC = Path(__file__).with_name("spec.json")


class AssemblerTest(unittest.TestCase):
    """Проверки представления четырёх команд."""

    def test_instruction_fields(self):
        program = parse_program(SPEC)
        self.assertEqual([item.describe() for item in program], [
            "A=5, B=58, C=40",
            "A=15, B=2, C=239",
            "A=16, B=22, C=40, D=298",
            "A=21, B=21, C=60, D=31",
        ])

    def test_invalid_load_fields(self):
        for value in (True, -1, 256, "5"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_instruction({"op": "load", "reg": 0, "value": value})
