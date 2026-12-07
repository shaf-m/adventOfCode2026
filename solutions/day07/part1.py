import re
from pathlib import Path

EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def solve(data: str) -> str:
    """Solve Day 7 Part 1: find the coordinates of SHOVEL."""
    known: dict[str, tuple[int, int]] = {}
    from_eqs: list[tuple[str, int, int, str]] = []
    btw_eqs: list[tuple[str, str, str]] = []

    for line in data.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            known[m.group(1)] = (int(m.group(2)), int(m.group(3)))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            from_eqs.append((m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            btw_eqs.append((m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized line: {line}")

    changed = True
    while changed:
        changed = False
        for y_var, dx, dy, x_var in from_eqs:
            if x_var in known and y_var not in known:
                known[y_var] = (known[x_var][0] + dx, known[x_var][1] + dy)
                changed = True
            elif y_var in known and x_var not in known:
                known[x_var] = (known[y_var][0] - dx, known[y_var][1] - dy)
                changed = True
        for z_var, x_var, y_var in btw_eqs:
            if x_var in known and y_var in known and z_var not in known:
                sx = known[x_var][0] + known[y_var][0]
                sy = known[x_var][1] + known[y_var][1]
                known[z_var] = (sx // 2, sy // 2)
                changed = True
            elif z_var in known and x_var in known and y_var not in known:
                known[y_var] = (
                    2 * known[z_var][0] - known[x_var][0],
                    2 * known[z_var][1] - known[x_var][1],
                )
                changed = True
            elif z_var in known and y_var in known and x_var not in known:
                known[x_var] = (
                    2 * known[z_var][0] - known[y_var][0],
                    2 * known[z_var][1] - known[y_var][1],
                )
                changed = True

    sx, sy = known["SHOVEL"]
    return f"{sx},{sy}"


if __name__ == "__main__":
    assert solve(EXAMPLE) == "10185,13797"
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day07_input.txt"
    print(solve(input_path.read_text()))
