import re
import sys
from dataclasses import dataclass

LINE = re.compile(
    r"Valve (?P<name>[A-Z]{2}) has flow rate=(?P<rate>\d+); "
    r"tunnels? leads? to valves? (?P<tunnels>[A-Z]{2}(?:, [A-Z]{2})*)"
)


@dataclass(frozen=True)
class Valve:
    name: str
    rate: int
    tunnels: tuple[str, ...]


type Graph = dict[str, Valve]


def parse_valve(line: str) -> Valve:
    if (m := LINE.fullmatch(line)) is None:
        raise ValueError(f"unrecognised line: {line!r}")
    return Valve(m["name"], int(m["rate"]), tuple(m["tunnels"].split(", ")))


def parse_graph(text: str) -> Graph:
    valves = [parse_valve(line.strip()) for line in text.strip().splitlines()]
    graph = {v.name: v for v in valves}
    for v in valves:
        if missing := [t for t in v.tunnels if t not in graph]:
            raise ValueError(f"{v.name} leads to unknown valves {missing}")
    return graph


type Distances = dict[str, dict[str, int]]


def metric_closure(graph: Graph) -> Distances:
    """Shortest path length between every pair of valves (Floyd-Warshall)"""
    inf = len(graph)  # longer than any shortest path
    dist = {a: {b: 0 if a == b else inf for b in graph} for a in graph}
    for v in graph.values():
        for t in v.tunnels:
            dist[v.name][t] = 1
    for k in graph:
        for i in graph:
            for j in graph:
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    return dist


def collapse(graph: Graph, start: str = "AA") -> Distances:
    """Keep only the start and valves worth opening, connected by shortest paths"""
    dist = metric_closure(graph)
    keep = [start, *(name for name, v in graph.items() if v.rate > 0)]
    return {a: {b: dist[a][b] for b in keep if b != a} for a in keep}


def best_per_opened(graph: Graph, minutes: int, start: str = "AA") -> dict[int, int]:
    """Most pressure released for each set of opened valves (as a bitmask)"""
    dist = collapse(graph, start)
    useful = [name for name in dist if name != start]
    bit = {name: 1 << i for i, name in enumerate(useful)}
    best: dict[int, int] = {}

    def visit(pos: str, minutes_left: int, opened: int, released: int) -> None:
        best[opened] = max(best.get(opened, 0), released)
        for nxt in useful:
            if opened & bit[nxt]:
                continue
            # walk there and spend one minute opening it
            remaining = minutes_left - dist[pos][nxt] - 1
            if remaining > 0:
                gain = graph[nxt].rate * remaining
                visit(nxt, remaining, opened | bit[nxt], released + gain)

    visit(start, minutes, 0, 0)
    return best


def part1(graph: Graph) -> int:
    return max(best_per_opened(graph, 30).values())


def part2(graph: Graph) -> int:
    # you and the elephant open disjoint sets of valves
    best = sorted(best_per_opened(graph, 26).items(), key=lambda kv: -kv[1])
    result = 0
    for i, (mine, a) in enumerate(best):
        if 2 * a <= result:
            break  # sorted descending: no later pair can beat result
        for theirs, b in best[i:]:
            if a + b <= result:
                break
            if not mine & theirs:
                result = a + b
    return result


EXAMPLE = """\
Valve AA has flow rate=0; tunnels lead to valves DD, II, BB
Valve BB has flow rate=13; tunnels lead to valves CC, AA
Valve CC has flow rate=2; tunnels lead to valves DD, BB
Valve DD has flow rate=20; tunnels lead to valves CC, AA, EE
Valve EE has flow rate=3; tunnels lead to valves FF, DD
Valve FF has flow rate=0; tunnels lead to valves EE, GG
Valve GG has flow rate=0; tunnels lead to valves FF, HH
Valve HH has flow rate=22; tunnel leads to valve GG
Valve II has flow rate=0; tunnels lead to valves AA, JJ
Valve JJ has flow rate=21; tunnel leads to valve II
"""


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else None
    text = open(path).read() if path else EXAMPLE
    graph = parse_graph(text)
    print(f"Part 1: {part1(graph)}")
    print(f"Part 2: {part2(graph)}")
