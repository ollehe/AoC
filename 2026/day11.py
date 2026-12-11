import re
from collections.abc import Callable
from dataclasses import dataclass
from operator import gt, lt

NUM = r"(-?\d+)"
INSTRUCTION = re.compile(
    rf"acc = (?:acc \+ {NUM}|{NUM} - acc)(?: if acc ([<>]) {NUM})?"
)


@dataclass(frozen=True)
class Condition:
    compare: Callable[[int, int], bool]
    bound: int

    def holds(self, acc: int) -> bool:
        return self.compare(acc, self.bound)


@dataclass(frozen=True)
class Instruction:
    """acc = sign * acc + value, optionally guarded by a condition"""

    sign: int
    value: int
    condition: Condition | None = None


def parse_line(line: str) -> Instruction:
    if not (m := INSTRUCTION.fullmatch(line)):
        raise ValueError(f"unrecognised instruction: {line!r}")
    added, subtracted_from, comparison, bound = m.groups()
    condition = (
        Condition(lt if comparison == "<" else gt, int(bound)) if comparison else None
    )
    if added is not None:
        return Instruction(1, int(added), condition)
    return Instruction(-1, int(subtracted_from), condition)


def parse(text: str) -> list[Instruction]:
    return [parse_line(line.strip()) for line in text.strip().splitlines()]


def evaluate(program: list[Instruction], acc: int) -> int:
    for instruction in program:
        if instruction.condition is None or instruction.condition.holds(acc):
            acc = instruction.sign * acc + instruction.value
    return acc


if __name__ == "__main__":
    with open("input.txt") as f:
        program = parse(f.read())
    print("Part 1:", evaluate(program, 2026))
