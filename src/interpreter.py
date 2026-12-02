"""Исполнение команд и выгрузка диапазона объединённой памяти."""

import argparse
import json
from pathlib import Path

from src.codec import decode
from src.isa import INSTRUCTION_BYTES, REGISTER_BITS


REGISTER_COUNT = 1 << REGISTER_BITS
MEMORY_SIZE = 1 << 21
BYTE_LIMIT = 1 << 8
EMPTY_CELL = 0


class Machine:
    """Разреженная память, регистры и счётчик команд."""

    def __init__(self, binary):
        if len(binary) > MEMORY_SIZE or len(binary) % INSTRUCTION_BYTES:
            raise ValueError("Недопустимый размер бинарной программы")
        self.memory = dict(enumerate(binary))
        self.registers = [EMPTY_CELL] * REGISTER_COUNT
        self.code_size = len(binary)
        self.operations = {
            "load": self.load,
            "read": self.read,
            "write": self.write,
            "not": self.invert,
        }

    def cell(self, address):
        """Прочитать ячейку, по умолчанию заполненную нулём."""
        check_address(address)
        return self.memory.get(address, EMPTY_CELL)

    def set_cell(self, address, value):
        """Записать значение по проверенному адресу."""
        check_address(address)
        self.memory[address] = value

    def load(self, reg, value):
        """Загрузить непосредственное значение."""
        self.registers[reg] = value

    def read(self, reg, address):
        """Прочитать значение по прямому адресу."""
        self.registers[reg] = self.cell(address)

    def write(self, src, base, offset):
        """Записать регистр по адресу база плюс смещение."""
        self.set_cell(self.registers[base] + offset, self.registers[src])

    def invert(self, src_addr, base, offset):
        """Прочитать операнд до записи, в том числе при совпадении адресов."""
        operand = self.cell(self.registers[src_addr])
        self.set_cell(self.registers[base] + offset, ~operand)

    def run(self):
        """Считать, декодировать и выполнить команды из общей памяти."""
        for pc in range(0, self.code_size, INSTRUCTION_BYTES):
            try:
                instruction = decode(self.fetch(pc))
                operation = self.operations[instruction.name]
                operation(*instruction.fields)
            except ValueError as error:
                raise ValueError(f"Адрес команды {pc}: {error}") from error

    def fetch(self, pc):
        """Прочитать пять ячеек общей памяти как байты команды."""
        values = [self.cell(pc + offset)
                  for offset in range(INSTRUCTION_BYTES)]
        if any(not 0 <= value < BYTE_LIMIT for value in values):
            raise ValueError("Ячейка кода содержит значение вне байта")
        return bytes(values)

    def dump(self, start, end):
        """Вернуть отображение адресов на значения, включая обе границы."""
        check_address(start)
        check_address(end)
        if start > end:
            raise ValueError("Начало диапазона больше конца")
        return {str(address): self.cell(address)
                for address in range(start, end + 1)}


def check_address(address):
    """Проверить адрес в пространстве памяти УВМ."""
    if not 0 <= address < MEMORY_SIZE:
        raise ValueError(f"Адрес вне памяти: {address}")


def main():
    """Принять бинарный файл, путь дампа и включительный диапазон."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ № 23")
    parser.add_argument("binary", type=Path)
    parser.add_argument("dump", type=Path)
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    args = parser.parse_args()
    try:
        machine = Machine(args.binary.read_bytes())
        machine.run()
        result = machine.dump(args.start, args.end)
        args.dump.parent.mkdir(parents=True, exist_ok=True)
        args.dump.write_text(json.dumps(result, indent=2) + "\n",
                             encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
