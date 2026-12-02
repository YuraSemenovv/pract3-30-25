"""Проверки исполнения и объединённой памяти."""

from pathlib import Path
import unittest

from src.assembler import parse_instruction, parse_program
from src.codec import encode
from src.interpreter import Machine


def execute_fixture(path):
    """Собрать и выполнить программу из файла."""
    binary = b"".join(map(encode, parse_program(path)))
    machine = Machine(binary)
    machine.run()
    return machine


class MachineTest(unittest.TestCase):
    """Проверки команд чтения, записи и загрузки."""

    def test_copy_array(self):
        machine = execute_fixture(Path(__file__).with_name("copy.json"))
        self.assertEqual(list(machine.dump(100, 102).values()), [12, 34, 56])
        self.assertEqual(list(machine.dump(120, 122).values()), [12, 34, 56])

    def test_code_and_data_share_memory(self):
        fields = {"op": "read", "reg": 1, "addr": 0}
        binary = encode(parse_instruction(fields))
        machine = Machine(binary)
        machine.run()
        self.assertEqual(machine.registers[1], binary[0])

    def test_incomplete_program_is_rejected(self):
        with self.assertRaises(ValueError):
            Machine(b"\x05")

    def test_not_uses_indirect_source_and_destination(self):
        machine = execute_fixture(Path(__file__).with_name("not.json"))
        self.assertEqual(list(machine.dump(100, 102).values()), [42, -43, 42])
