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


def trim(values: range, condition: Condition, holds: bool) -> range:
    """The part of values where condition.holds(v) == holds. May be empty"""
    # the first value where the condition changes its answer
    split = condition.bound + (condition.compare is gt)
    if (condition.compare is lt) == holds:
        return range(values.start, min(values.stop, split))
    return range(max(values.start, split), values.stop)


def merge(ranges: list[range]) -> list[range]:
    """Sorted and non-overlapping, with empty ranges dropped"""
    merged: list[range] = []
    for r in sorted(filter(None, ranges), key=lambda r: r.start):
        if merged and r.start <= merged[-1].stop:
            merged[-1] = range(merged[-1].start, max(merged[-1].stop, r.stop))
        else:
            merged.append(r)
    return merged


def step_back(instruction: Instruction, ranges: list[range]) -> list[range]:
    """Every acc which this instruction turns into a value in ranges"""
    sign, value, condition = instruction.sign, instruction.value, instruction.condition
    # undo acc = sign * acc + value, where a negative sign swaps the ends
    if sign == 1:
        ran = [range(r.start - value, r.stop - value) for r in ranges]
    else:
        ran = [range(value - r.stop + 1, value - r.start + 1) for r in ranges]
    if condition is None:
        return merge(ran)
    ran = [trim(r, condition, holds=True) for r in ran]
    skipped = [trim(r, condition, holds=False) for r in ranges]
    return merge(ran + skipped)


def invert(program: list[Instruction], target: int) -> list[range]:
    """Every starting acc for which the program ends at target"""
    ranges = [range(target, target + 1)]
    for instruction in reversed(program):
        ranges = step_back(instruction, ranges)
    return ranges


if __name__ == "__main__":
    with open("input.txt") as f:
        program = parse(f.read())
    print("Part 1:", evaluate(program, 2026))
    print("Part 2:", sum(map(len, invert(program, 2026))))
