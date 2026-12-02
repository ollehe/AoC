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

    @staticmethod
    def throw_rock(hailstones: list[Hailstone]) -> tuple[Vec, Vec]:
        """
        Initial position P and velocity V of a rock that hits every hailstone.

        The rock hits hailstone i (position p_i, velocity v_i) at time t_i:

            P + t_i*V = p_i + t_i*v_i  =>  P - p_i = -t_i*(V - v_i)

        So P - p_i and V - v_i are parallel, and their cross product vanishes,
        which removes t_i:

            (P - p_i) x (V - v_i) = 0
            P x V - P x v_i - p_i x V + p_i x v_i = 0

        The only nonlinear term, P x V, is the same for every hailstone, so it
        cancels when subtracting the equations of hailstones i and j:

            P x (v_j - v_i) + (p_j - p_i) x V = p_j x v_j - p_i x v_i

        This is 3 linear equations in the 6 unknowns (P, V). Two pairs, (0, 1)
        and (0, 2), give a 6x6 linear system, solved exactly with integers.
        """
        rows: list[list[int]] = []
        rhs: list[int] = []
        h0 = hailstones[0]
        for hj in hailstones[1:3]:
            w = sub(hj.velocity, h0.velocity)
            d = sub(hj.position, h0.position)
            # P x w as a matrix acting on P, d x V as a matrix acting on V
            p_cross = [[0, w[2], -w[1]], [-w[2], 0, w[0]], [w[1], -w[0], 0]]
            v_cross = [[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]
            right = sub(
                cross(hj.position, hj.velocity), cross(h0.position, h0.velocity)
            )
            for k in range(3):
                rows.append(p_cross[k] + v_cross[k])
                rhs.append(right[k])
        x = solve_integer_system(rows, rhs)
        return (x[0], x[1], x[2]), (x[3], x[4], x[5])


Vec = tuple[int, int, int]


def sub(a: Vec, b: Vec) -> Vec:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def cross(a: Vec, b: Vec) -> Vec:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def solve_integer_system(a: list[list[int]], b: list[int]) -> list[int]:
    """
    Solves a*x = b exactly for an integer solution x, using fraction-free
    (Bareiss) elimination so all intermediate values stay integers.
    """
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    prev = 1
    for k in range(n):
        if m[k][k] == 0:
            swap = next((r for r in range(k + 1, n) if m[r][k] != 0), None)
            if swap is None:
                raise ValueError("Singular system")
            m[k], m[swap] = m[swap], m[k]
        for i in range(k + 1, n):
            for j in range(k + 1, n + 1):
                # Bareiss guarantees this division is exact
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
            m[i][k] = 0
        prev = m[k][k]
    # Back substitution; the solution is integer, so divisions are exact
    x = [0] * n
    for i in reversed(range(n)):
        num = m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))
        x[i], remainder = divmod(num, m[i][i])
        assert remainder == 0, "Solution is not integer"
    return x


if __name__ == "__main__":
    test = Hailstone.parse_hailstones(TEST_DATA.splitlines())
    assert Hailstone.count_intersections(test, 7, 27) == 2
    assert Hailstone.throw_rock(test) == ((24, 13, 10), (-3, 1, 2))

    with open("input.txt") as f:
        hailstones = Hailstone.parse_hailstones(f.readlines())
    print(
        "Part 1: ",
        Hailstone.count_intersections(hailstones, 200000000000000, 400000000000000),
    )
    position, _ = Hailstone.throw_rock(hailstones)
    print("Part 2: ", sum(position))
