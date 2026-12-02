from __future__ import annotations

from collections import deque

X = 0
Y = 1
Z = 2
# LETTERS: list[str] = ['A', 'B','C','D','E','F','G']


class Brick:
    def __init__(self, intervals: list[range], id: int):
        self.letter: str = ""
        self.intervals = intervals
        self.above: set[Brick] = set()
        self.below: set[Brick] = set()
        self.id = id
        self.stable: bool = True

    @staticmethod
    def parse_bricks(data: list[str]) -> list[Brick]:
        """
        Parses input (as list of strings) and outputs a list of Bricks
        """
        bricks: list[Brick] = [] * len(data)
        for index, line in enumerate(data):
            start, stop = line.split("~")
            x_start, y_start, z_start = (int(s) for s in start.split(","))
            x_stop, y_stop, z_stop = (int(s) for s in stop.split(","))
            x0, x1 = min(x_start, x_stop), max(x_start, x_stop)
            y0, y1 = min(y_start, y_stop), max(y_start, y_stop)
            z0, z1 = min(z_start, z_stop), max(z_start, z_stop)
            x = range(x0, x1 + 1)
            y = range(y0, y1 + 1)
            z = range(z0, z1 + 1)
            new_brick = Brick(intervals=[x, y, z], id=index)
            # new_brick.letter = LETTERS[index]
            bricks.append(new_brick)
        return bricks

    def __ge__(self, a: int) -> bool:
        return self.intervals[Z].start >= a

    def __gt__(self, a: int) -> bool:
        return self.intervals[Z].start > a

    def decrease(self, step: int = 1) -> None:
        self.intervals[Z] = range(
            self.intervals[Z].start - step, self.intervals[Z].stop - step
        )
        return

    def increase(self) -> None:
        self.intervals[Z] = range(
            self.intervals[Z].start + 1, self.intervals[Z].stop + 1
        )
        return

    def intersect(self: Brick, other: Brick) -> bool:
        def cap(r1: range, r2: range) -> bool:
            return r1.start <= r2.stop - 1 and r2.start <= r1.stop - 1

        return all(cap(a, b) for a, b in zip(self.intervals, other.intervals))

    @staticmethod
    def fall(sorted_bricks: list[Brick]) -> None:
        fallen_bricks: list[Brick] = []
        height: int = 0
        for brick in sorted_bricks:
            distance: int = brick.intervals[Z].start - height
            brick.decrease(step=distance)
            is_falling: bool = brick >= 1
            while is_falling:
                brick.decrease()
                for other_brick in fallen_bricks:
                    if other_brick == brick:
                        continue
                    elif brick.intersect(other_brick):
                        brick.below.add(other_brick)
                        other_brick.above.add(brick)
                        is_falling = False
                is_falling = is_falling and brick >= 1
            brick.increase()
            height = max(height, brick.intervals[Z].stop)
            fallen_bricks.append(brick)

        return

    def __str__(self) -> str:
        """
        Used for debugging
        """
        return (
            f"{self.letter} "
            f"{self.intervals[X].start},"
            f"{self.intervals[Y].start},"
            f"{self.intervals[Z].start}~"
            f"{self.intervals[X].stop - 1},"
            f"{self.intervals[Y].stop - 1},"
            f"{self.intervals[Z].stop - 1}"
        )

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Brick):
            return False
        return self.id == other.id

    def can_disintegrate(self) -> bool:
        return all(len(brick.below) > 1 for brick in self.above)

    def compute_chain_reaction(self) -> int:
        """
        Number of other bricks that fall if this brick is disintegrated
        """
        fallen: set[Brick] = {self}
        queue: deque[Brick] = deque(self.above)
        while queue:
            brick = queue.popleft()
            if brick in fallen:
                continue
            # Falls only once all its supports have fallen
            if brick.below <= fallen:
                fallen.add(brick)
                queue.extend(brick.above)
        return len(fallen) - 1


if __name__ == "__main__":
    # Parse
    bricks: list[Brick] = []
    with open("input.txt") as f:
        lines = f.readlines()
        bricks = Brick.parse_bricks(lines)
    # Sort
    bricks.sort(key=lambda brick: brick.intervals[Z].start)
    # Fall
    Brick.fall(bricks)
    # Check which can be disintegrate
    number_of_stable_bricks = 0
    stable: list[Brick] = []
    unstable: list[Brick] = []
    for brick in bricks:
        if brick.can_disintegrate():
            number_of_stable_bricks += 1
            stable.append(brick)
        else:
            brick.stable = False
            unstable.append(brick)
    print("Part 1: ", number_of_stable_bricks)
    print(
        "Total number of bricks",
        len(bricks),
        "Number of unstable bricks: ",
        len(bricks) - number_of_stable_bricks,
    )
    # Only unstable bricks can trigger a chain reaction
    print("Part 2: ", sum(brick.compute_chain_reaction() for brick in unstable))
