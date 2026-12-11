import sys
from collections.abc import Iterator
from dataclasses import dataclass

FACES = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


@dataclass(frozen=True)
class Cube:
    x: int
    y: int
    z: int

    def neighbours(self) -> Iterator[Cube]:
        """The six cubes sharing a face with this one"""
        for dx, dy, dz in FACES:
            yield Cube(self.x + dx, self.y + dy, self.z + dz)


def parse_cube(line: str) -> Cube:
    match line.split(","):
        case [x, y, z]:
            return Cube(int(x), int(y), int(z))
        case _:
            raise ValueError(f"expected x,y,z: {line!r}")


def parse_droplet(text: str) -> frozenset[Cube]:
    return frozenset(parse_cube(line.strip()) for line in text.strip().splitlines())


def surface_area(droplet: frozenset[Cube]) -> int:
    """Faces not touching another cube of the droplet"""
    return sum(n not in droplet for cube in droplet for n in cube.neighbours())


EXAMPLE = """\
2,2,2
1,2,2
3,2,2
2,1,2
2,3,2
2,2,1
2,2,3
2,2,4
2,2,6
1,2,5
3,2,5
2,1,5
2,3,5
"""


if __name__ == "__main__":
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else EXAMPLE
    droplet = parse_droplet(text)
    print(f"Part 1: {surface_area(droplet)}")
