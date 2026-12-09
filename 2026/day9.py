from collections import deque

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


if __name__ == "__main__":
    with open("input.txt") as f:
        grid = parse(f.read())
    deduce(grid)
    print("Part 1:", print_time(grid))
