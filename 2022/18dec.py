import sys
from collections import deque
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


def exterior_surface_area(droplet: frozenset[Cube]) -> int:
    """Faces the steam reaches, flooding air from outside a padded bounding box

    The padding makes the box's outer shell all air and connected, so one
    corner reaches all outside air. Each air cell is visited once, so every
    attempt to step into lava is a distinct exterior face.
    """
    lo = Cube(*(min(getattr(c, a) for c in droplet) - 1 for a in "xyz"))
    hi = Cube(*(max(getattr(c, a) for c in droplet) + 1 for a in "xyz"))

    def in_box(c: Cube) -> bool:
        return lo.x <= c.x <= hi.x and lo.y <= c.y <= hi.y and lo.z <= c.z <= hi.z

    faces = 0
    seen = {lo}
    queue = deque([lo])
    while queue:
        for n in queue.popleft().neighbours():
            if n in droplet:
                faces += 1
            elif in_box(n) and n not in seen:
                seen.add(n)
                queue.append(n)
    return faces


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
    print(f"Part 2: {exterior_surface_area(droplet)}")
