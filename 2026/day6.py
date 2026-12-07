from collections import defaultdict, deque
from collections.abc import Iterable
from math import isqrt

type Point = tuple[int, int]

# where part 2 says lights 1, 2 and 3 go
ANCHORS: dict[int, Point] = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def parse(text: str) -> dict[int, set[int]]:
    """Maps each light to its neighbours. Wires go both ways"""
    wires: dict[int, set[int]] = defaultdict(set)
    for line in text.split():
        light, others = line.split("-")
        for other in others.split(","):
            wires[int(light)].add(int(other))
            wires[int(other)].add(int(light))
    return dict(wires)


def distances_from(
    wires: dict[int, set[int]], sources: Iterable[int]
) -> dict[int, int]:
    """BFS giving each light's distance to the nearest source"""
    distance = dict.fromkeys(sources, 0)
    queue = deque(distance)
    while queue:
        light = queue.popleft()
        for neighbour in wires[light]:
            if neighbour not in distance:
                distance[neighbour] = distance[light] + 1
                queue.append(neighbour)
    return distance


def distances_to_boundary(wires: dict[int, set[int]]) -> dict[int, int]:
    """Boundary lights have fewer than 4 neighbours"""
    return distances_from(
        wires, (light for light, near in wires.items() if len(near) < 4)
    )


def find_middle(wires: dict[int, set[int]]) -> int:
    distance = distances_to_boundary(wires)
    return max(distance, key=distance.get)


def grid_positions(wires: dict[int, set[int]]) -> dict[int, Point]:
    """Positions with one corner at (0,0) and an adjacent one at (side,0)"""
    side = isqrt(len(wires)) - 1
    origin = next(light for light, near in wires.items() if len(near) == 2)
    from_origin = distances_from(wires, [origin])
    other = next(
        light
        for light, near in wires.items()
        if len(near) == 2 and from_origin[light] == side
    )
    from_other = distances_from(wires, [other])

    positions = {}
    for light, a in from_origin.items():
        # a = x + y and b = (side - x) + y
        x = (a - from_other[light] + side) // 2
        positions[light] = x, a - x
    return positions


def locate(
    wires: dict[int, set[int]], light: int, anchors: dict[int, Point] = ANCHORS
) -> Point:
    """Solve puzzle = M * grid + t using the three anchors"""
    grid = grid_positions(wires)
    first, second, third = anchors

    def delta(points: dict[int, Point], to: int) -> Point:
        return points[to][0] - points[first][0], points[to][1] - points[first][1]

    # M * [u v] = [U V], inverting [u v] to get M
    (ux, uy), (vx, vy) = delta(grid, second), delta(grid, third)
    (Ux, Uy), (Vx, Vy) = delta(anchors, second), delta(anchors, third)
    det = ux * vy - vx * uy
    scaled = (
        (Ux * vy - Vx * uy, Vx * ux - Ux * vx),
        (Uy * vy - Vy * uy, Vy * ux - Uy * vx),
    )

    # a rotation or flip has one +-1 in each row and column
    size = abs(det)
    rows = sorted(tuple(map(abs, row)) for row in scaled)
    if not size or rows != [(0, size), (size, 0)]:
        raise ValueError("anchors don't fit a rotated or flipped grid")
    (a, b), (c, d) = ((n // det for n in row) for row in scaled)

    dx, dy = delta(grid, light)
    tx, ty = anchors[first]
    return tx + a * dx + b * dy, ty + c * dx + d * dy


if __name__ == "__main__":
    with open("input.txt") as f:
        wires = parse(f.read())
    print("Part 1:", find_middle(wires))
    x, y = locate(wires, 2026)
    print(f"Part 2: {x},{y}")
