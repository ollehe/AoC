from collections.abc import Callable

Button = Callable[[int], int]
MAX_DISPLAY = 9999


def parse(line: str) -> list[Button]:
    """Turns each [button] into a function from the displayed value to the new one"""
    buttons: list[Button] = []
    for token in line.split():
        label = token.strip("[]")
        if label == "oct":
            buttons.append(lambda n: int(oct(n)[2:]))
        elif label == "bksp":
            buttons.append(lambda n: n // 10)
        elif "->" in label:
            a, b = label.split("->")
            buttons.append(lambda n, a=a, b=b: int(str(n).replace(a, b)))
        elif label.startswith("*"):
            buttons.append(lambda n, k=int(label[1:]): n * k)
        elif label.startswith("/"):
            buttons.append(lambda n, k=int(label[1:]): n // k)
        else:
            buttons.append(lambda n, a=label: int(f"{n}{a}"))
    return buttons


def limited(button: Button) -> Button:
    """Button that does nothing if the result would not fit on the screen"""

    def press(n: int) -> int:
        new = button(n)
        return new if new <= MAX_DISPLAY else n

    return press


def sum_reachable(buttons: list[Button], presses: int | None = None) -> int:
    """
    Sum of every distinct number reachable from 0 in at most `presses` presses,
    or in any number of presses if `presses` is None
    """
    seen: set[int] = {0}
    frontier: set[int] = {0}
    used = 0
    while frontier and (presses is None or used < presses):
        # a number seen earlier had at least as many presses left
        frontier = {button(n) for n in frontier for button in buttons} - seen
        seen |= frontier
        used += 1
    return sum(seen)


if __name__ == "__main__":
    with open("input.txt") as f:
        buttons = parse(f.readline())
    print("Part 1:", sum_reachable(buttons, presses=3))
    print("Part 2:", sum_reachable([limited(b) for b in buttons]))
