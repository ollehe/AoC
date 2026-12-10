from heapq import heappop, heappush
from math import inf, prod

CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))

Position = tuple[int, int]  # (row, col)
Region = dict[Position, str]  # every tile a robot may stand on
Moves = list[dict[Position, Position]]  # per direction, where each tile leads
Distances = dict[Position, int]


def parse_region(grid: list[str]) -> Region:
    return {
        (row, col): tile
        for row, line in enumerate(grid)
        for col, tile in enumerate(line)
        if tile != CRYSTAL
    }


def parse(text: str) -> list[Region]:
    """Regions are separated by blank lines"""
    return [parse_region(block.split()) for block in text.strip().split("\n\n")]


def build_moves(region: Region) -> Moves:
    moves = []
    for d_row, d_col in DIRECTIONS:
        move = {}
        for row, col in region:
            there = (row + d_row, col + d_col)
            move[row, col] = there if there in region else (row, col)
        moves.append(move)
    return moves


def distances_to(shelter: Position, moves: Moves) -> Distances:
    """BFS outwards from a shelter, which works since every move can be undone"""
    distance = {shelter: 0}
    queue = [shelter]
    for here in queue:  # grows while iterating
        for move in moves:
            there = move[here]
            if there not in distance:
                distance[there] = distance[here] + 1
                queue.append(there)
    return distance


def min_broadcasts(robots: list[Position], targets: list[Distances], moves: Moves) -> int:
    """A* over the positions of all robots, targets[i] guiding robots[i]"""

    def bound(state: tuple[Position, ...]) -> int:
        # no robot can arrive faster than it would on its own
        return max(distance[tile] for distance, tile in zip(targets, state))

    start = tuple(robots)
    best = {start: 0}
    # ordered by instructions so far + lower bound on the rest
    queue = [(bound(start), 0, start)]
    while queue:
        _, instructions, state = heappop(queue)
        if bound(state) == 0:  # everyone is sheltered
            return instructions
        for move in moves:
            moved = tuple(move[tile] for tile in state)
            if instructions + 1 < best.get(moved, inf):
                best[moved] = instructions + 1
                total = instructions + 1 + bound(moved)
                heappush(queue, (total, instructions + 1, moved))
    raise ValueError("the shelters can't all be filled")


def solve(region: Region) -> tuple[int, int]:
    """Instructions needed for part 1 and part 2"""
    moves = build_moves(region)
    robots = [position for position, tile in region.items() if tile == ROBOT]
    shelters = [position for position, tile in region.items() if tile == SHELTER]
    distances = [distances_to(shelter, moves) for shelter in shelters]
    # each robot can only reach one of the shelters
    targets = [next(d for d in distances if robot in d) for robot in robots]
    one_at_a_time = sum(target[robot] for robot, target in zip(robots, targets))
    return one_at_a_time, min_broadcasts(robots, targets, moves)


if __name__ == "__main__":
    with open("input.txt") as f:
        regions = parse(f.read())
    part1, part2 = zip(*map(solve, regions))
    print("Part 1:", prod(part1))
    print("Part 2:", prod(part2))
