import math
from pathlib import Path


def parse_input(data: str) -> tuple[str, int, int]:
    """Parse seed, password start (1-based), and password length from input text."""
    fields: dict[str, str] = {}
    for line in data.strip().splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            fields[key.strip()] = val.strip()
    return (
        fields["Seed"],
        int(fields["Password start"]),
        int(fields["Password length"]),
    )


def char_at(seed: str, idx: int) -> str:
    """Return the 0-based character at `idx` in the infinitely extended string."""
    seed_len = len(seed)
    while idx >= seed_len:
        x = idx - seed_len
        n = (math.isqrt(8 * x + 1) + 1) // 2
        d = x - (n * (n - 1)) // 2
        idx = 2 * n - 2 - d
    return seed[idx]


def solve(data: str, offset: int = 100_000_000_000_000) -> str:
    """Compute the password starting at (Password start + offset) in 1-based indexing."""
    seed, start, length = parse_input(data)
    start_idx = start + offset - 1
    return "".join(char_at(seed, start_idx + i) for i in range(length))


EXAMPLE = """Seed: abcde
Password start: 60
Password length: 8"""

assert solve(EXAMPLE, offset=0) == "dceacbed", f"Part 1 example failed: {solve(EXAMPLE, offset=0)}"
assert solve(EXAMPLE) == "edebcaac", f"Part 2 example failed: {solve(EXAMPLE)}"


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day08_input.txt"
    data = input_path.read_text(encoding="utf-8")
    print(solve(data))
