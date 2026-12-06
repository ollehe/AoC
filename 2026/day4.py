UNKNOWN = "?"


def parse(text: str) -> list[str]:
    """One barcode per line"""
    return text.split()


def fits(barcode: str, length: int) -> bool:
    """True if a pattern of this length can print every known color"""
    for start in range(length):
        # positions start, start+length, ... must all show the same color
        colors = set(barcode[start::length]) - {UNKNOWN}
        if len(colors) > 1:
            return False
    return True


def min_instructions(barcode: str) -> int:
    """A pattern as long as the barcode always fits, so the search ends"""
    return next(
        length for length in range(1, len(barcode) + 1) if fits(barcode, length)
    )


if __name__ == "__main__":
    with open("input.txt") as f:
        barcodes = parse(f.read())
    print("Part 1:", sum(min_instructions(barcode) for barcode in barcodes))
    print("Part 2:", min_instructions("".join(barcodes)))
