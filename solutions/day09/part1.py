from pathlib import Path

TILES = {
    "|": (1, 1, 0, 0),
    "-": (0, 0, 1, 1),
    "F": (0, 1, 0, 1),
    "7": (0, 1, 1, 0),
    "L": (1, 0, 0, 1),
    "J": (1, 0, 1, 0),
}
REV_TILES = {v: k for k, v in TILES.items()}
BASE_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def deduce_grid(data: str) -> list[str]:
    grid = [list(line) for line in data.strip().splitlines() if line.strip()]
    rows = len(grid)
    cols = len(grid[0])

    # H[r][c] = horizontal edge between (r, c-1) and (r, c), with boundary at c=0 and c=cols
    # V[r][c] = vertical edge between (r-1, c) and (r, c), with boundary at r=0 and r=rows
    h_edges: list[list[int | None]] = [[None] * (cols + 1) for _ in range(rows)]
    v_edges: list[list[int | None]] = [[None] * cols for _ in range(rows + 1)]

    for r in range(rows):
        h_edges[r][0] = 0
        h_edges[r][cols] = 0
    for c in range(cols):
        v_edges[0][c] = 0
        v_edges[rows][c] = 0

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                v_edges[r][c] = 0
                v_edges[r + 1][c] = 0
                h_edges[r][c] = 0
                h_edges[r][c + 1] = 0
            elif ch in TILES:
                u, d, l, ri = TILES[ch]
                v_edges[r][c] = u
                v_edges[r + 1][c] = d
                h_edges[r][c] = l
                h_edges[r][c + 1] = ri

    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == "#":
                    continue
                edges = (v_edges[r][c], v_edges[r + 1][c], h_edges[r][c], h_edges[r][c + 1])
                ones = sum(1 for e in edges if e == 1)
                zeros = sum(1 for e in edges if e == 0)
                if ones > 2 or zeros > 2:
                    raise ValueError(f"Contradiction at ({r}, {c}): {edges}")
                fill: int | None = None
                if ones == 2 and zeros < 2:
                    fill = 0
                elif zeros == 2 and ones < 2:
                    fill = 1
                if fill is not None:
                    if v_edges[r][c] is None:
                        v_edges[r][c] = fill
                        changed = True
                    if v_edges[r + 1][c] is None:
                        v_edges[r + 1][c] = fill
                        changed = True
                    if h_edges[r][c] is None:
                        h_edges[r][c] = fill
                        changed = True
                    if h_edges[r][c + 1] is None:
                        h_edges[r][c + 1] = fill
                        changed = True

    result = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            else:
                state = (v_edges[r][c], v_edges[r + 1][c], h_edges[r][c], h_edges[r][c + 1])
                if None in state:
                    row_chars.append(".")
                else:
                    row_chars.append(REV_TILES[state])  # type: ignore[arg-type]
        result.append("".join(row_chars))
    return result


def solve(data: str) -> int:
    deduced = deduce_grid(data)
    total = 0
    for r, row in enumerate(deduced):
        for c, ch in enumerate(row):
            if ch in BASE_TIMES:
                pos_factor = 1 + r + 1000 * c
                total += BASE_TIMES[ch] * pos_factor
    return total


if __name__ == "__main__":
    ex1 = """
...#..
......
F...F.
L..7..
......
...#..
""".strip()
    ex1_expected_grid = """
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
""".strip().splitlines()
    assert deduce_grid(ex1) == ex1_expected_grid
    assert solve(ex1) == 290521

    ex2 = """
F-7
|#|
L-J
""".strip()
    assert solve(ex2) == 50104

    ex3 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".strip()
    ex3_expected_grid = """
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
""".strip().splitlines()
    assert deduce_grid(ex3) == ex3_expected_grid
    assert solve(ex3) == 1853455

    input_path = Path(__file__).resolve().parents[2] / "cache" / "day09_input.txt"
    puzzle_data = input_path.read_text()
    print(solve(puzzle_data))
