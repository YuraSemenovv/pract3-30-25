"""Разбор JSON-программы и интерфейс командной строки."""

import argparse
import json
from pathlib import Path

from src.codec import encode, hex_bytes
from src.isa import Instruction, SPECS


def parse_instruction(data):
    """Проверить мнемонику, имена полей и диапазоны значений."""
    if not isinstance(data, dict):
        raise ValueError("Команда должна быть объектом JSON")
    name = data.get("op")
    if not isinstance(name, str) or name not in SPECS:
        raise ValueError(f"Неизвестная команда: {name!r}")
    _, fields = SPECS[name]
    required = {"op", *(key for key, _, _ in fields)}
    if data.keys() != required:
        raise ValueError(f"Ожидаются поля: {', '.join(sorted(required))}")
    values = []
    for key, _, width in fields:
        value = data[key]
        if type(value) is not int or not 0 <= value < 1 << width:
            raise ValueError(f"{key}: нужно целое от 0 до {(1 << width) - 1}")
        values.append(value)
    return Instruction(name, tuple(values))


def parse_program(path):
    """Прочитать массив команд и указать индекс ошибочной записи."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, list):
        raise ValueError("Программа должна быть массивом JSON")
    program = []
    for index, item in enumerate(data, 1):
        try:
            program.append(parse_instruction(item))
        except ValueError as error:
            raise ValueError(f"Команда {index}: {error}") from error
    return program


def main():
    """Разобрать аргументы и выполнить этап трансляции."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ № 23")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--ir", action="store_true")
    args = parser.parse_args()
    try:
        program = parse_program(args.source)
        if args.ir:
            for instruction in program:
                print(instruction.describe())
            return
        encoded = [encode(instruction) for instruction in program]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(b"".join(encoded))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    print(f"Ассемблировано команд: {len(program)}")
    if args.test:
        for word in encoded:
            print(hex_bytes(word))


if __name__ == "__main__":
    main()
