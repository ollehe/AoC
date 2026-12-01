from collections import defaultdict

counts: dict[int, int] = defaultdict(int)
max_count: int = 0
with open("input.txt") as f:
    lines = f.readlines()
    for line in lines:
        num: int = int(line.strip())
        counts[num] += 1
        max_count = max(counts[num], max_count)

num_counts: list[tuple[int, int]] = sorted(counts.items(), key=lambda x: -x[1])

print("Part 1:", num_counts[0][0] * num_counts[1][0] * num_counts[2][0])

print("Part 2:", num_counts[-1][0] * num_counts[-2][0] * num_counts[-3][0])
