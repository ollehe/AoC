import re
from dataclasses import dataclass
from fractions import Fraction

# Each line is a linear equation, solved by Gaussian elimination

type Point = tuple[int, int]

NAME = r"([A-Z]+)"
NUM = r"([+-]?\d+)"

AT = re.compile(rf"{NAME} is at {NUM},{NUM}")
OFFSET = re.compile(rf"{NAME} is {NUM},{NUM} from {NAME}")
BETWEEN = re.compile(rf"{NAME} is between {NAME} and {NAME}")


@dataclass
class Equation:
    """sum(coeff * name) == (x, y)"""

    coeffs: dict[str, Fraction]
    x: Fraction = Fraction(0)
    y: Fraction = Fraction(0)

    def add(self, name: str, coeff: Fraction) -> None:
        total = self.coeffs.get(name, 0) + coeff
        if total:
            self.coeffs[name] = total
        else:
            self.coeffs.pop(name, None)

    def eliminate(self, name: str, pivot: Equation) -> None:
        """Remove name by subtracting a multiple of pivot, where it has coeff 1"""
        factor = self.coeffs[name]
        for other, coeff in pivot.coeffs.items():
            self.add(other, -factor * coeff)
        self.x -= factor * pivot.x
        self.y -= factor * pivot.y


def parse_equation(line: str) -> Equation:
    eq = Equation({})
    if m := AT.fullmatch(line):
        name, x, y = m.groups()
        eq.add(name, Fraction(1))
        eq.x, eq.y = Fraction(x), Fraction(y)
    elif m := OFFSET.fullmatch(line):
        name, dx, dy, origin = m.groups()
        eq.add(name, Fraction(1))
        eq.add(origin, Fraction(-1))
        eq.x, eq.y = Fraction(dx), Fraction(dy)
    elif m := BETWEEN.fullmatch(line):
        name, a, b = m.groups()
        eq.add(name, Fraction(2))
        eq.add(a, Fraction(-1))
        eq.add(b, Fraction(-1))
    else:
        raise ValueError(f"unrecognised instruction: {line!r}")
    return eq


def eliminate_all(equations: list[Equation]) -> dict[str, Equation]:
    """Reduced row echelon form, keyed by each row's pivot name"""
    pivots: dict[str, Equation] = {}
    for eq in equations:
        for name in [n for n in eq.coeffs if n in pivots]:
            eq.eliminate(name, pivots[name])
        if not eq.coeffs:
            # follows from earlier equations, unless it contradicts them
            if eq.x or eq.y:
                raise ValueError("the instructions contradict each other")
            continue

        pivot, scale = next(iter(eq.coeffs.items()))
        eq = Equation(
            {n: c / scale for n, c in eq.coeffs.items()}, eq.x / scale, eq.y / scale
        )
        for other in pivots.values():
            if pivot in other.coeffs:
                other.eliminate(pivot, eq)
        pivots[pivot] = eq
    return pivots


def solve_linear(text: str, target: str) -> Point:
    equations = [parse_equation(line.strip()) for line in text.strip().splitlines()]
    row = eliminate_all(equations).get(target)
    # any other name left in the row is a free variable
    if row is None or len(row.coeffs) != 1:
        raise ValueError(f"{target} is not determined by the instructions")
    if not (row.x.is_integer() and row.y.is_integer()):
        raise ValueError(f"{target} is not at integer coordinates: {row.x},{row.y}")
    return int(row.x), int(row.y)


if __name__ == "__main__":
    with open("input.txt") as f:
        text = f.read()
    for part, target in enumerate(("SHOVEL", "X"), start=1):
        x, y = solve_linear(text, target)
        print(f"Part {part}: {x},{y}")
