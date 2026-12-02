"""Контрольные примеры спецификации и проверка парсера."""

from pathlib import Path
import unittest

from src.assembler import parse_instruction, parse_program
from src.codec import decode, encode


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

    def test_reference_bytes(self):
        expected = ("45 47 01 00 00", "4F 78 07 00 00",
                    "D0 42 55 02 00", "B5 E2 3F 00 00")
        for instruction, reference in zip(parse_program(SPEC), expected):
            with self.subTest(instruction=instruction.name):
                self.assertEqual(encode(instruction), bytes.fromhex(reference))
                self.assertEqual(decode(bytes.fromhex(reference)), instruction)
