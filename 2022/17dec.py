import sys
from dataclasses import dataclass

type Cell = tuple[int, int]  # (x, y), y grows upwards, floor at y = -1

WIDTH = 7

SHAPES = [
    """
####
""",
    """
.#.
###
.#.
""",
    """
..#
..#
###
""",
    """
#
#
#
#
""",
    """
##
##
""",
]


def parse_shape(drawing: str) -> frozenset[Cell]:
    """Cells of a shape relative to its bottom-left corner"""
    rows = drawing.strip().splitlines()
    return frozenset(
        (x, y)
        for y, row in enumerate(reversed(rows))
        for x, char in enumerate(row)
        if char == "#"
    )


@dataclass
class Rock:
    shape: frozenset[Cell]
    x: int
    y: int

    def cells(self, dx: int = 0, dy: int = 0) -> list[Cell]:
        return [(self.x + cx + dx, self.y + cy + dy) for cx, cy in self.shape]

    def collides(self, grid: set[Cell], dx: int, dy: int) -> bool:
        return any(
            not 0 <= x < WIDTH or y < 0 or (x, y) in grid
            for x, y in self.cells(dx, dy)
        )

    def try_move(self, grid: set[Cell], dx: int, dy: int) -> bool:
        if self.collides(grid, dx, dy):
            return False
        self.x += dx
        self.y += dy
        return True


def visible_top(grid: set[Cell], height: int) -> tuple[int, ...]:
    """The empty cells a 1x1 probe can reach from above, relative to the top

    Rocks only ever move sideways or down, so the probe does too. Anything
    the probe can't reach, no rock can ever reach either. Rows run from the
    top (the first free row) down to the lowest reachable one, each row
    flattened to WIDTH entries of 1 (reachable) or 0.
    """
    reached = {(x, height) for x in range(WIDTH)}
    stack = list(reached)
    while stack:
        x, y = stack.pop()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)):
            cell = (nx, ny)
            if (
                0 <= nx < WIDTH
                and ny >= 0
                and cell not in grid
                and cell not in reached
            ):
                reached.add(cell)
                stack.append(cell)

    bottom = min(y for _, y in reached)
    return tuple(
        int((x, y) in reached)
        for y in range(height, bottom - 1, -1)
        for x in range(WIDTH)
    )


def show(key: tuple[int, ...]) -> str:
    rows = (key[i : i + WIDTH] for i in range(0, len(key), WIDTH))
    return "\n".join("|" + "".join(".#"[1 - v] for v in row) + "|" for row in rows)


def tower_height(jets: str, rocks: int) -> int:
    shapes = [parse_shape(s) for s in SHAPES]
    pushes = [1 if c == ">" else -1 for c in jets.strip()]
    grid: set[Cell] = set()
    height = 0  # first free row
    jet = 0  # kept modulo len(pushes)
    heights = [0]  # heights[i]: tower height after i rocks
    seen: dict[tuple[int, int, tuple[int, ...]], int] = {}
    for i in range(rocks):
        # the state before rock i falls decides everything from here on
        state = (i % len(shapes), jet, visible_top(grid, height))
        if (start := seen.get(state)) is not None:
            cycle_length = i - start
            cycle_height = height - heights[start]
            cycles, remainder = divmod(rocks - start, cycle_length)
            # the leftover rocks repeat the first `remainder` rocks of a cycle
            extra = heights[start + remainder] - heights[start]
            return heights[start] + cycles * cycle_height + extra
        seen[state] = i

        rock = Rock(shapes[i % len(shapes)], x=2, y=height + 3)
        while True:
            rock.try_move(grid, pushes[jet], 0)
            jet = (jet + 1) % len(pushes)
            if not rock.try_move(grid, 0, -1):
                break
        grid.update(rock.cells())
        height = max(height, rock.y + max(cy for _, cy in rock.shape) + 1)
        heights.append(height)
    return height


EXAMPLE = ">>><<><>><<<>><>>><<<>>><<<><<<>><>><<>>"


if __name__ == "__main__":
    jets = open(sys.argv[1]).read() if len(sys.argv) > 1 else EXAMPLE
    print(f"Part 1: {tower_height(jets, 2022)}")
    print(f"Part 2: {tower_height(jets, 1_000_000_000_000)}")
