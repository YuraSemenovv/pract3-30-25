"""Описание полей команд и их внутреннее представление."""

from dataclasses import dataclass


OPCODE_BITS = 5
REGISTER_BITS = 6
INSTRUCTION_BYTES = 5
LOAD = 5
READ = 15
WRITE = 16
NOT = 21

SPECS = {
    "load": (LOAD, (("reg", 5, REGISTER_BITS), ("value", 11, 8))),
    "read": (READ, (("reg", 5, REGISTER_BITS), ("addr", 11, 21))),
    "write": (WRITE, (
        ("src", 5, REGISTER_BITS), ("base", 11, REGISTER_BITS),
        ("offset", 17, 15),
    )),
    "not": (NOT, (
        ("src_addr", 5, REGISTER_BITS), ("base", 11, REGISTER_BITS),
        ("offset", 17, 15),
    )),
}


@dataclass(frozen=True)
class Instruction:
    """Мнемоника и значения полей B, C и, при наличии, D."""

    name: str
    fields: tuple[int, ...]

    def describe(self):
        """Напечатать поля в формате примеров из методички."""
        opcode, _ = SPECS[self.name]
        pairs = zip("ABCD", (opcode, *self.fields))
        return ", ".join(f"{letter}={value}" for letter, value in pairs)
