from math import isqrt

PART2_OFFSET = 100_000_000_000_000


def parse(text: str) -> tuple[str, int, int]:
    """Returns seed, password start and password length from 'Name: value' lines"""
    seed, start, length = (line.split(": ")[1] for line in text.splitlines())
    return seed, int(start), int(length)


def source_position(i: int, seed_length: int) -> int:
    """The position that position i (1-based, past the seed) was copied from"""
    # solves for the step k whose block contains i
    k = (1 + isqrt(8 * (i - seed_length - 1) + 1)) // 2
    block_start = seed_length + k * (k - 1) // 2 + 1
    return block_start + 2 * k - 1 - i


def letter_at(seed: str, i: int) -> str:
    while i > len(seed):
        i = source_position(i, len(seed))
    return seed[i - 1]


def find_password(seed: str, password_start: int, password_length: int) -> str:
    end = password_start + password_length
    return "".join(letter_at(seed, i) for i in range(password_start, end))


if __name__ == "__main__":
    with open("input.txt") as f:
        seed, password_start, password_length = parse(f.read())
    print("Part 1:", find_password(seed, password_start, password_length))
    print("Part 2:", find_password(seed, password_start + PART2_OFFSET, password_length))
