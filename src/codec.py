"""Преобразование команд в пятибайтовые слова little-endian."""

from src.isa import INSTRUCTION_BYTES, OPCODE_BITS, Instruction, SPECS


OPCODE_MASK = (1 << OPCODE_BITS) - 1
NAMES_BY_OPCODE = {opcode: name for name, (opcode, _) in SPECS.items()}


def encode(instruction):
    """Упаковать поля в заданные разряды без знакового расширения."""
    opcode, fields = SPECS[instruction.name]
    word = opcode
    for value, (_, shift, _) in zip(instruction.fields, fields):
        word |= value << shift
    return word.to_bytes(INSTRUCTION_BYTES, "little")


def decode(encoded):
    """Распаковать слово, проверив длину и зарезервированные биты."""
    if len(encoded) != INSTRUCTION_BYTES:
        raise ValueError("Неполная команда")
    word = int.from_bytes(encoded, "little")
    opcode = word & OPCODE_MASK
    if opcode not in NAMES_BY_OPCODE:
        raise ValueError(f"Неизвестный код операции: {opcode}")
    name = NAMES_BY_OPCODE[opcode]
    _, fields = SPECS[name]
    _, last_shift, last_width = fields[-1]
    if word >> (last_shift + last_width):
        raise ValueError("Установлены зарезервированные биты")
    values = tuple((word >> shift) & ((1 << width) - 1)
                   for _, shift, width in fields)
    return Instruction(name, values)


def hex_bytes(encoded):
    """Представить байты в формате методички."""
    return ", ".join(f"0x{value:02X}" for value in encoded)
