from dataclasses import dataclass
from itertools import combinations

TREE = "#"


@dataclass
class Tree:
    row: int
    col: int


def get_positions(grid: list[str]) -> list[list[Tree]]:
    positions: list[list[Tree]] = []
    for i, row in enumerate(grid):
        occupied: list[Tree] = []
        for j, ch in enumerate(row):
            if ch == TREE:
                occupied.append(Tree(row=i, col=j))
        positions.append(occupied)
    return positions


def count_number_of_squares(grid: list[str]) -> int:
    count: int = 0
    rows = len(grid)
    for row, trees in enumerate(get_positions(grid)):
        # each pair in a row is a candidate top edge
        for left, right in combinations(trees, 2):
            bottom = row + right.col - left.col
            if (
                bottom < rows
                and grid[bottom][left.col] == TREE
                and grid[bottom][right.col] == TREE
            ):
                count += 1
    return count


if __name__ == "__main__":
    with open("input.txt") as f:
        grid = f.read().split()
    print("Part 1:", count_number_of_squares(grid))
