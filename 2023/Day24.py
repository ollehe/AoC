from __future__ import annotations

from dataclasses import dataclass

TEST_DATA = """\
19, 13, 30 @ -2,  1, -2
18, 19, 22 @ -1, -1, -2
20, 25, 34 @ -2, -2, -4
12, 31, 28 @ -1, -2, -1
20, 19, 15 @  1, -5, -3
"""


@dataclass
class Hailstone:
    position: tuple[int, int, int]
    velocity: tuple[int, int, int]

    @staticmethod
    def parse_hailstones(data: list[str]) -> list[Hailstone]:
        """
        Parses input (as list of strings) and outputs a list of Hailstones
        """
        hailstones: list[Hailstone] = []
        for line in data:
            if not line.strip():
                continue
            position, velocity = line.split("@")
            px, py, pz = (int(s) for s in position.split(","))
            vx, vy, vz = (int(s) for s in velocity.split(","))
            hailstones.append(Hailstone((px, py, pz), (vx, vy, vz)))
        return hailstones

    def crosses_within(self, other: Hailstone, low: int, high: int) -> bool:
        """
        Whether the future xy-paths cross inside [low, high] in both x and y
        """
        (pax, pay, _), (vax, vay, _) = self.position, self.velocity
        (pbx, pby, _), (vbx, vby, _) = other.position, other.velocity
        dx, dy = pbx - pax, pby - pay
        # Cramer's rule on pa + t*va = pb + s*vb, with t = t_num/det, s = s_num/det
        det = vbx * vay - vax * vby
        if det == 0:
            return False
        t_num = vbx * dy - dx * vby
        s_num = vax * dy - vay * dx
        # Make det positive so inequalities keep direction when scaled by det
        if det < 0:
            det, t_num, s_num = -det, -t_num, -s_num
        if t_num < 0 or s_num < 0:
            return False
        # Crossing point scaled by det: p*det + v*t_num
        x = pax * det + vax * t_num
        y = pay * det + vay * t_num
        return low * det <= x <= high * det and low * det <= y <= high * det

    @staticmethod
    def count_intersections(hailstones: list[Hailstone], low: int, high: int) -> int:
        count = 0
        for i, a in enumerate(hailstones):
            for b in hailstones[i + 1 :]:
                if a.crosses_within(b, low, high):
                    count += 1
        return count


if __name__ == "__main__":
    test = Hailstone.parse_hailstones(TEST_DATA.splitlines())
    assert Hailstone.count_intersections(test, 7, 27) == 2

    with open("input.txt") as f:
        hailstones = Hailstone.parse_hailstones(f.readlines())
    print(
        "Part 1: ",
        Hailstone.count_intersections(hailstones, 200000000000000, 400000000000000),
    )
