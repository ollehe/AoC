from dataclasses import dataclass
from itertools import permutations

TREE = "#"


@dataclass(frozen=True)
class Tree:
    row: int
    col: int


def get_positions(grid: list[str]) -> set[Tree]:
    return {
        Tree(row=i, col=j)
        for i, row in enumerate(grid)
        for j, ch in enumerate(row)
        if ch == TREE
    }


def forms_a_square(trees: set[Tree], left: Tree, right: Tree) -> bool:
    """True if left->right is the top edge of a grid-aligned square"""
    if left.row != right.row or right.col <= left.col:
        return False
    bottom = left.row + right.col - left.col
    return Tree(bottom, left.col) in trees and Tree(bottom, right.col) in trees


def forms_a_rotated_square(trees: set[Tree], a: Tree, b: Tree) -> bool:
    """True if a->b is a side of a square on its left"""
    dr, dc = b.row - a.row, b.col - a.col
    # turn a->b 90 degrees, always the same way
    sr, sc = -dc, dr
    return (
        Tree(b.row + sr, b.col + sc) in trees and Tree(a.row + sr, a.col + sc) in trees
    )


def count_number_of_squares(grid: list[str], part2: bool) -> int:
    trees = get_positions(grid)
    count = 0
    for a, b in permutations(trees, 2):
        if not part2:
            count += forms_a_square(trees, a, b)
        else:
            count += forms_a_rotated_square(trees, a, b)
    # each rotated square is found once per side
    return count // 4 if part2 else count


if __name__ == "__main__":
    with open("input.txt") as f:
        grid = f.read().split()
    print("Part 1:", count_number_of_squares(grid, part2=False))
    print("Part 2:", count_number_of_squares(grid, part2=True))
