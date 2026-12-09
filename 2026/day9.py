from collections import deque
from collections.abc import Iterator

Direction = tuple[int, int]  # (row step, column step)

UP: Direction = (-1, 0)
DOWN: Direction = (1, 0)
LEFT: Direction = (0, -1)
RIGHT: Direction = (0, 1)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

OBSTRUCTION = "#"
DAMAGED = "."

# every trace connects in exactly two directions
CONNECTIONS: dict[str, frozenset[Direction]] = {
    "|": frozenset({UP, DOWN}),
    "-": frozenset({LEFT, RIGHT}),
    "F": frozenset({DOWN, RIGHT}),
    "7": frozenset({DOWN, LEFT}),
    "L": frozenset({UP, RIGHT}),
    "J": frozenset({UP, LEFT}),
}
PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

Position = tuple[int, int]  # (row, column)
Region = list[Position]


def parse(text: str) -> list[list[str]]:
    """Mainboard as rows of tiles, indexed grid[row][col]"""
    return [list(line) for line in text.split()]


def tile_at(grid: list[list[str]], row: int, col: int) -> str:
    """Tile at a position, with everything outside the board counting as an obstruction"""
    if 0 <= row < len(grid) and 0 <= col < len(grid[0]):
        return grid[row][col]
    return OBSTRUCTION


def possible_traces(grid: list[list[str]], row: int, col: int) -> list[str]:
    """Traces that fit a damaged tile given the neighbours that are already known"""
    must: set[Direction] = set()
    blocked: set[Direction] = set()
    for direction in DIRECTIONS:
        d_row, d_col = direction
        neighbour = tile_at(grid, row + d_row, col + d_col)
        if neighbour == DAMAGED:
            continue
        # a neighbour only connects to us if it points back at us
        points_back = (-d_row, -d_col) in CONNECTIONS.get(neighbour, ())
        (must if points_back else blocked).add(direction)
    return [
        trace
        for trace, directions in CONNECTIONS.items()
        if must <= directions and not directions & blocked
    ]


def deduce(grid: list[list[str]]) -> None:
    """Fills in every damaged tile that has only one possible trace"""
    queue = deque(
        (row, col)
        for row, line in enumerate(grid)
        for col, tile in enumerate(line)
        if tile == DAMAGED
    )
    while queue:
        row, col = queue.popleft()
        if grid[row][col] != DAMAGED:
            continue
        traces = possible_traces(grid, row, col)
        if len(traces) != 1:
            continue
        grid[row][col] = traces[0]
        # the new trace may settle the damaged tiles around it
        for d_row, d_col in DIRECTIONS:
            if tile_at(grid, row + d_row, col + d_col) == DAMAGED:
                queue.append((row + d_row, col + d_col))


def position_factor(row: int, col: int) -> int:
    return 1 + row + 1000 * col


def print_time(grid: list[list[str]]) -> int:
    return sum(
        PRINT_TIME[tile] * position_factor(row, col)
        for row, line in enumerate(grid)
        for col, tile in enumerate(line)
        if tile in PRINT_TIME
    )


def find_regions(grid: list[list[str]]) -> list[Region]:
    """Groups of damaged tiles that touch along an edge, each in row-major order"""
    seen: set[Position] = set()
    regions: list[Region] = []
    for row, line in enumerate(grid):
        for col, tile in enumerate(line):
            if tile != DAMAGED or (row, col) in seen:
                continue
            seen.add((row, col))
            stack = [(row, col)]
            region: Region = []
            while stack:
                here = stack.pop()
                region.append(here)
                for d_row, d_col in DIRECTIONS:
                    there = (here[0] + d_row, here[1] + d_col)
                    if tile_at(grid, *there) == DAMAGED and there not in seen:
                        seen.add(there)
                        stack.append(there)
            regions.append(sorted(region))
    return regions


def fillings(grid: list[list[str]], region: Region) -> list[dict[Position, str]]:
    """Every way to fill a region so that each tile has two matching connections"""
    in_region = set(region)
    chosen: dict[Position, str] = {}
    found: list[dict[Position, str]] = []

    def edge(row: int, col: int, direction: Direction) -> bool | None:
        """Whether the neighbour connects back, or None if it isn't decided yet"""
        there = (row + direction[0], col + direction[1])
        if there in in_region:
            if there not in chosen:
                return None
            neighbour = chosen[there]
        else:
            neighbour = tile_at(grid, *there)
        return (-direction[0], -direction[1]) in CONNECTIONS.get(neighbour, ())

    def search(index: int) -> None:
        if index == len(region):
            found.append(dict(chosen))
            return
        row, col = region[index]
        for trace, directions in CONNECTIONS.items():
            if all(edge(row, col, d) in (None, d in directions) for d in DIRECTIONS):
                chosen[(row, col)] = trace
                search(index + 1)
                del chosen[(row, col)]

    search(0)
    return found


Filling = dict[Position, str]


def fill(grid: list[list[str]], filling: Filling) -> None:
    for (row, col), trace in filling.items():
        grid[row][col] = trace


def clear(grid: list[list[str]], filling: Filling) -> None:
    for row, col in filling:
        grid[row][col] = DAMAGED


def loop_length(grid: list[list[str]], start: Position) -> int | None:
    """Number of tiles in the loop through a trace, or None if its wire doesn't close"""
    here = start
    direction = next(iter(CONNECTIONS[grid[start[0]][start[1]]]))
    length = 0
    while True:
        length += 1
        there = (here[0] + direction[0], here[1] + direction[1])
        tile = tile_at(grid, *there)
        back = (-direction[0], -direction[1])
        if back not in CONNECTIONS.get(tile, ()):
            return None
        if there == start:
            return length
        here = there
        direction = next(d for d in CONNECTIONS[tile] if d != back)


def closes_loop(
    grid: list[list[str]], region: Region, filling: Filling, total: int
) -> bool:
    """
    True if filling the region closes a loop that doesn't cover all `total` tiles.
    A new loop has to pass through the region.
    """
    fill(grid, filling)
    closed = False
    for tile in region:
        length = loop_length(grid, tile)
        if length is not None and length < total:
            closed = True
            break
    clear(grid, filling)
    return closed


def settle(grid: list[list[str]], total: int) -> list[tuple[Region, list[Filling]]]:
    """
    Fills in every region that has only one filling which doesn't close a loop
    early. Each one can rule out fillings elsewhere, so repeat until nothing
    changes. Returns the regions that are still open, with their fillings.
    """
    pending = [(region, fillings(grid, region)) for region in find_regions(grid)]
    changed = True
    while changed:
        changed = False
        still_open = []
        for region, options in pending:
            options = [f for f in options if not closes_loop(grid, region, f, total)]
            if len(options) == 1:
                fill(grid, options[0])
                changed = True
            else:
                still_open.append((region, options))
        pending = still_open
    return pending


def solutions(
    grid: list[list[str]], pending: list[tuple[Region, list[Filling]]], total: int
) -> Iterator[int]:
    """Print time of every way to fill the open regions so all traces form one loop"""
    if not pending:
        start = next(
            (row, col)
            for row, line in enumerate(grid)
            for col, tile in enumerate(line)
            if tile in CONNECTIONS
        )
        if loop_length(grid, start) == total:
            yield print_time(grid)
        return
    (region, options), rest = pending[0], pending[1:]
    for filling in options:
        if not closes_loop(grid, region, filling, total):
            fill(grid, filling)
            yield from solutions(grid, rest, total)
            clear(grid, filling)


if __name__ == "__main__":
    with open("input.txt") as f:
        grid = parse(f.read())
    deduce(grid)
    print("Part 1:", print_time(grid))
    total = sum(tile != OBSTRUCTION for line in grid for tile in line)
    pending = settle(grid, total)
    (answer,) = set(solutions(grid, pending, total))
    print("Part 2:", answer)
