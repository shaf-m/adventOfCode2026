from pathlib import Path


def min_instructions(barcode: str) -> int:
    """Return the shortest repeating instruction length matching all known colors."""
    n = len(barcode)
    for p in range(1, n + 1):
        valid = True
        for r in range(p):
            seen = None
            for i in range(r, n, p):
                ch = barcode[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return p
    return n


def solve(data: str) -> int:
    """Sum the minimum instructions required across all barcodes."""
    lines = [line.strip() for line in data.splitlines() if line.strip()]
    return sum(min_instructions(line) for line in lines)


EXAMPLE = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

assert min_instructions("rgbrgbrgbr") == 3
assert min_instructions("?rv") == 2
assert min_instructions("o??v???y") == 5
assert min_instructions("??bg?v??") == 4
assert min_instructions("??b?????") == 1
assert min_instructions("???") == 1
assert solve(EXAMPLE) == 16

if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day04_input.txt"
    data = input_path.read_text(encoding="utf-8")
    print(solve(data))
