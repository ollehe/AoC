import heapq
import re
from collections import defaultdict, deque
from dataclasses import dataclass

# What the puzzle asks for
START_ROOM = "T"
EXPANSIONS = 8

WALL = "#"
FLOOR = "."

HEADER = re.compile(r'Room "?(.)"?:')


@dataclass(frozen=True)
class Room:
    name: str
    # recursive mode: a square grid of room names to fill in
    template: tuple[str, ...]
    # mundane mode: a square grid of walls and floors, with a door on each side
    layout: tuple[str, ...]


def parse_room(name: str, block: str) -> Room:
    rows = block.split()
    size, rest = divmod(len(rows), 2)
    template, layout = tuple(rows[:size]), tuple(rows[size:])
    if rest or any(len(row) != size for row in rows):
        raise ValueError(f"room {name} has two square grids of the same size")
    return Room(name, template, layout)


def parse(text: str) -> dict[str, Room]:
    """Maps each room name to its recursive and mundane form"""
    # splitting on a capture group alternates names with the grids after them
    _, *parts = HEADER.split(text)
    rooms = {
        name: parse_room(name, block) for name, block in zip(parts[::2], parts[1::2])
    }

    for room in rooms.values():
        for name in set("".join(room.template)) - rooms.keys():
            raise ValueError(f"room {room.name} asks for unknown room {name}")
        if set("".join(room.layout)) - {WALL, FLOOR}:
            raise ValueError(f"room {room.name} has something besides walls and floor")
    return rooms


# Door tables: the shortest distance between the doors of a block, inside it.
#
# A level-0 block is a mundane room with 4 doors. A level-k block is an n x n
# arrangement of level-(k-1) blocks, with n**k doors on each side. A door is
# (side, index along that side). Doors that connect to no other door are
# left out, which is what keeps the tables small.
NORTH, EAST, SOUTH, WEST = range(4)

type Door = tuple[int, int]
type Table = dict[Door, dict[Door, int]]  # symmetric


def door_cells(room: Room) -> list[tuple[int, int]]:
    """The floor cell on each side of a mundane room, in side order"""
    layout, n = room.layout, len(room.layout)
    sides = [
        [(0, c) for c in range(n) if layout[0][c] == FLOOR],
        [(r, n - 1) for r in range(n) if layout[r][n - 1] == FLOOR],
        [(n - 1, c) for c in range(n) if layout[n - 1][c] == FLOOR],
        [(r, 0) for r in range(n) if layout[r][0] == FLOOR],
    ]
    if any(len(cells) != 1 for cells in sides):
        raise ValueError(f"room {room.name} needs exactly one door on each side")
    return [cells[0] for cells in sides]


def level_zero(room: Room) -> Table:
    doors = door_cells(room)
    n = len(room.layout)
    table: Table = {(side, 0): {} for side in range(4)}
    for side, source in enumerate(doors):
        distance = {source: 0}
        queue = deque([source])
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if (
                    0 <= nr < n
                    and 0 <= nc < n
                    and room.layout[nr][nc] == FLOOR
                    and (nr, nc) not in distance
                ):
                    distance[nr, nc] = distance[r, c] + 1
                    queue.append((nr, nc))
        for other, cell in enumerate(doors):
            if other != side and cell in distance:
                table[side, 0][other, 0] = distance[cell]
    return table


def prune(table: Table) -> Table:
    """Drop every entry that is just the sum of two others, as in A -> B -> C"""
    return {
        p: {
            q: d
            for q, d in near.items()
            if not any(
                r != q and (rest := table[r].get(q)) is not None and dr + rest == d
                for r, dr in near.items()
            )
        }
        for p, near in table.items()
    }


def collapse(tables: dict[str, Table], template: tuple[str, ...], m: int) -> Table:
    """Table of a block made of the blocks in template, with m doors a side each"""
    n = len(template)
    # a door of one of the blocks: (row, col, side, index)
    type Node = tuple[int, int, int, int]
    adjacent: defaultdict[Node, list[tuple[Node, int]]] = defaultdict(list)

    def connect(a: Node, b: Node, cost: int) -> None:
        adjacent[a].append((b, cost))
        adjacent[b].append((a, cost))

    for row in range(n):
        for col in range(n):
            for p, near in tables[template[row][col]].items():
                for q, d in near.items():
                    if p < q:
                        connect((row, col, *p), (row, col, *q), d)

    # a step from one block into the next, between doors that face each other
    for row, col, side, j in list(adjacent):
        if side == EAST and (row, col + 1, WEST, j) in adjacent:
            connect((row, col, side, j), (row, col + 1, WEST, j), 1)
        if side == SOUTH and (row + 1, col, NORTH, j) in adjacent:
            connect((row, col, side, j), (row + 1, col, NORTH, j), 1)

    outer: dict[Node, Door] = {}
    for node in adjacent:
        row, col, side, j = node
        if side == NORTH and row == 0:
            outer[node] = side, col * m + j
        elif side == SOUTH and row == n - 1:
            outer[node] = side, col * m + j
        elif side == WEST and col == 0:
            outer[node] = side, row * m + j
        elif side == EAST and col == n - 1:
            outer[node] = side, row * m + j

    table: Table = {}
    for source, door in outer.items():
        best = {source: 0}
        heap = [(0, source)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > best[u]:
                continue
            for v, cost in adjacent[u]:
                if d + cost < best.get(v, d + cost + 1):
                    best[v] = d + cost
                    heapq.heappush(heap, (d + cost, v))
        for node, d in best.items():
            if node in outer and node != source:
                table.setdefault(door, {})[outer[node]] = d
    return table


def crossing(table: Table) -> int | None:
    """Fewest steps from any west door to any east door"""
    return min(
        (
            d
            for (side, _), near in table.items()
            if side == WEST
            for (other, _), d in near.items()
            if other == EAST
        ),
        default=None,
    )


def solve(rooms: dict[str, Room], expansions: int = EXPANSIONS) -> int | None:
    """Level 0 is a mundane room, and each expansion adds one level above it"""
    n = len(rooms[START_ROOM].template)
    tables = {name: prune(level_zero(room)) for name, room in rooms.items()}
    m = 1
    for _ in range(expansions + 1):
        tables = {
            name: prune(collapse(tables, room.template, m))
            for name, room in rooms.items()
        }
        m *= n
    return crossing(tables[START_ROOM])


if __name__ == "__main__":
    with open("input.txt") as f:
        rooms = parse(f.read())
    print("Part 1:", solve(rooms))
