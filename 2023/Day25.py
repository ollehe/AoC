from __future__ import annotations

from collections import defaultdict

import networkx as nx

TEST_DATA = """\
jqt: rhn xhk nvd
rsh: frs pzl lsr
xhk: hfx
cmg: qnr nvd lhk bvb
rhn: xhk bvb hfx
bvb: xhk hfx
pzl: lsr hfx nvd
qnr: nvd
ntq: jqt hfx bvb xhk
nvd: lhk
lsr: lhk
rzs: qnr cmg lsr rsh
frs: qnr lhk lsr
"""

Graph = dict[str, set[str]]


def parse_graph(data: list[str]) -> Graph:
    """
    Parses input (as list of strings) into an undirected adjacency map
    """
    graph: defaultdict[str, set[str]] = defaultdict(set)
    for line in data:
        if not line.strip():
            continue
        node, neighbours = line.split(":")
        for neighbour in neighbours.split():
            graph[node].add(neighbour)
            graph[neighbour].add(node)
    return dict(graph)


def split_groups(graph: Graph) -> int:
    """
    Product of the two group sizes after removing the global minimum edge cut
    """
    cut_size, (left, right) = nx.stoer_wagner(nx.Graph(graph))
    assert cut_size == 3, f"Expected a 3-wire cut, got {cut_size}"
    return len(left) * len(right)


if __name__ == "__main__":
    assert split_groups(parse_graph(TEST_DATA.splitlines())) == 54

    with open("input.txt") as f:
        graph = parse_graph(f.readlines())
    print("Part 1: ", split_groups(graph))
