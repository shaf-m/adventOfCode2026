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


def solve(data: str) -> str:
    """Extend the seed until it covers the requested slice and return the password."""
    seed, start, length = parse_input(data)
    target_len = start - 1 + length
    s = seed
    n = 1
    while len(s) < target_len:
        chunk = s[n - 1 : 2 * n - 1]
        s += chunk[::-1]
        n += 1
    return s[start - 1 : target_len]


EXAMPLE = """Seed: abcde
Password start: 60
Password length: 8"""

assert solve(EXAMPLE) == "dceacbed", f"Expected dceacbed, got {solve(EXAMPLE)}"


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day08_input.txt"
    data = input_path.read_text(encoding="utf-8")
    print(solve(data))
