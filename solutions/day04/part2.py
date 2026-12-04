from pathlib import Path


COLORS = ("r", "o", "y", "g", "b", "v")


def min_instructions_fast(barcode: str) -> int:
    """Find the shortest repeating instruction length using bitset conflict detection."""
    n = len(barcode)
    if n == 0:
        return 0

    known = 0
    masks = {c: 0 for c in COLORS}
    for i, ch in enumerate(barcode):
        if ch != "?":
            bit = 1 << i
            known |= bit
            masks[ch] |= bit

    if known == 0:
        return 1

    others = {c: known ^ masks[c] for c in COLORS}
    active_colors = [c for c in COLORS if masks[c] and others[c]]
    if not active_colors:
        # At most one distinct color appears in the entire barcode.
        return 1

    # bad[d] is True iff there exist i, i+d with different known colors.
    bad = bytearray(n)
    for d in range(1, n):
        for c in active_colors:
            if (masks[c] << d) & others[c]:
                bad[d] = 1
                break

    for p in range(1, n + 1):
        if not any(bad[p::p]):
            return p
    return n


def solve(data: str) -> int:
    """Remove all whitespace to form a single barcode and return min instructions."""
    barcode = "".join(data.split())
    return min_instructions_fast(barcode)


EXAMPLE_PART2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""

assert min_instructions_fast("rgbrgbrgbr") == 3
assert min_instructions_fast("?rv") == 2
assert min_instructions_fast("o??v???y") == 5
assert min_instructions_fast("??bg?v??") == 4
assert min_instructions_fast("??b?????") == 1
assert min_instructions_fast("???") == 1
assert solve(EXAMPLE_PART2) == 16

if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day04_input.txt"
    data = input_path.read_text(encoding="utf-8")
    print(solve(data))
