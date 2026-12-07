from collections import defaultdict, deque


def parse(text: str) -> dict[int, set[int]]:
    """Maps each light to its neighbours. Wires go both ways"""
    wires: dict[int, set[int]] = defaultdict(set)
    for line in text.split():
        light, others = line.split("-")
        for other in others.split(","):
            wires[int(light)].add(int(other))
            wires[int(other)].add(int(light))
    return dict(wires)


def distances_to_boundary(wires: dict[int, set[int]]) -> dict[int, int]:
    """BFS inwards from the boundary lights, which have fewer than 4 neighbours"""
    distance = {light: 0 for light, near in wires.items() if len(near) < 4}
    queue = deque(distance)
    while queue:
        light = queue.popleft()
        for neighbour in wires[light]:
            if neighbour not in distance:
                distance[neighbour] = distance[light] + 1
                queue.append(neighbour)
    return distance


def find_middle(wires: dict[int, set[int]]) -> int:
    distance = distances_to_boundary(wires)
    return max(distance, key=distance.get)


if __name__ == "__main__":
    with open("input.txt") as f:
        wires = parse(f.read())
    print("Part 1:", find_middle(wires))
