from collections import deque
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


def propagate_with_subtour(
    grid: list[list[str]],
    h_edges: list[list[int | None]],
    v_edges: list[list[int | None]],
    total_cells: int,
    seeds: list[tuple[int, int]] | None = None,
) -> bool:
    rows = len(grid)
    cols = len(grid[0])

    q = deque(
        seeds
        if seeds is not None
        else ((r, c) for r in range(rows) for c in range(cols) if grid[r][c] != "#")
    )
    inq = set(q)

    while q:
        r, c = q.popleft()
        inq.discard((r, c))
        if grid[r][c] == "#":
            continue
        edges = (v_edges[r][c], v_edges[r + 1][c], h_edges[r][c], h_edges[r][c + 1])
        ones = sum(1 for e in edges if e == 1)
        zeros = sum(1 for e in edges if e == 0)
        if ones > 2 or zeros > 2:
            return False

        fill: int | None = None
        if ones == 2 and zeros < 2:
            fill = 0
        elif zeros == 2 and ones < 2:
            fill = 1

        if fill is not None:
            neighbors = (
                (v_edges, r, c, r - 1, c),
                (v_edges, r + 1, c, r + 1, c),
                (h_edges, r, c, r, c - 1),
                (h_edges, r, c + 1, r, c + 1),
            )
            for arr, er, ec, nr, nc in neighbors:
                if arr[er][ec] is None:
                    arr[er][ec] = fill
                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in inq:
                        q.append((nr, nc))
                        inq.add((nr, nc))

    # Union-Find over current 1-edges to detect premature cycles and forbid closing them
    parent = list(range(rows * cols))
    size = [1] * (rows * cols)

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> bool:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        return True

    for r in range(rows):
        for c in range(1, cols):
            if h_edges[r][c] == 1:
                if not union(r * cols + c - 1, r * cols + c):
                    if size[find(r * cols + c)] < total_cells:
                        return False
    for r in range(1, rows):
        for c in range(cols):
            if v_edges[r][c] == 1:
                if not union((r - 1) * cols + c, r * cols + c):
                    if size[find(r * cols + c)] < total_cells:
                        return False

    new_seeds: list[tuple[int, int]] = []
    for r in range(rows):
        for c in range(1, cols):
            if h_edges[r][c] is None:
                ra, rb = find(r * cols + c - 1), find(r * cols + c)
                if ra == rb and size[ra] < total_cells:
                    h_edges[r][c] = 0
                    new_seeds.append((r, c - 1))
                    new_seeds.append((r, c))
    for r in range(1, rows):
        for c in range(cols):
            if v_edges[r][c] is None:
                ra, rb = find((r - 1) * cols + c), find(r * cols + c)
                if ra == rb and size[ra] < total_cells:
                    v_edges[r][c] = 0
                    new_seeds.append((r - 1, c))
                    new_seeds.append((r, c))

    if new_seeds:
        return propagate_with_subtour(grid, h_edges, v_edges, total_cells, new_seeds)
    return True


def _copy_state(
    h_edges: list[list[int | None]], v_edges: list[list[int | None]]
) -> tuple[list[list[int | None]], list[list[int | None]]]:
    return [row[:] for row in h_edges], [row[:] for row in v_edges]


def _search(
    grid: list[list[str]],
    h_edges: list[list[int | None]],
    v_edges: list[list[int | None]],
    total_cells: int,
) -> tuple[list[list[int | None]], list[list[int | None]]] | None:
    rows = len(grid)
    cols = len(grid[0])

    # Find first unknown edge
    target: tuple[str, int, int, list[tuple[int, int]]] | None = None
    for r in range(rows):
        for c in range(1, cols):
            if h_edges[r][c] is None:
                target = ("H", r, c, [(r, c - 1), (r, c)])
                break
        if target is not None:
            break
    if target is None:
        for r in range(1, rows):
            for c in range(cols):
                if v_edges[r][c] is None:
                    target = ("V", r, c, [(r - 1, c), (r, c)])
                    break
            if target is not None:
                break

    if target is None:
        return h_edges, v_edges

    kind, tr, tc, seeds = target
    for val in (1, 0):
        nh, nv = _copy_state(h_edges, v_edges)
        if kind == "H":
            nh[tr][tc] = val
        else:
            nv[tr][tc] = val
        if propagate_with_subtour(grid, nh, nv, total_cells, seeds):
            res = _search(grid, nh, nv, total_cells)
            if res is not None:
                return res
    return None


def solve_grid(data: str) -> list[str]:
    grid = [list(line) for line in data.strip().splitlines() if line.strip()]
    rows = len(grid)
    cols = len(grid[0])
    total_cells = sum(1 for r in range(rows) for c in range(cols) if grid[r][c] != "#")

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

    if not propagate_with_subtour(grid, h_edges, v_edges, total_cells):
        raise ValueError("Unsatisfiable puzzle during initial propagation")

    solved = _search(grid, h_edges, v_edges, total_cells)
    if solved is None:
        raise ValueError("No valid single-loop solution found")
    h_edges, v_edges = solved

    result = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            else:
                state = (v_edges[r][c], v_edges[r + 1][c], h_edges[r][c], h_edges[r][c + 1])
                ch = REV_TILES[state]  # type: ignore[arg-type]
                if grid[r][c] != "." and grid[r][c] != ch:
                    raise ValueError(f"Mismatch at ({r}, {c}): expected {grid[r][c]}, got {ch}")
                row_chars.append(ch)
        result.append("".join(row_chars))

    _verify_single_loop(result, total_cells)
    return result


def _verify_single_loop(solved_grid: list[str], total_cells: int) -> None:
    rows = len(solved_grid)
    cols = len(solved_grid[0])
    start = None
    for r in range(rows):
        for c in range(cols):
            if solved_grid[r][c] != "#":
                start = (r, c)
                break
        if start is not None:
            break
    assert start is not None

    visited = {start}
    cur = start
    prev = None
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    while True:
        r, c = cur
        mask = TILES[solved_grid[r][c]]
        nbrs = [(r + dr, c + dc) for flag, (dr, dc) in zip(mask, dirs) if flag]
        assert len(nbrs) == 2
        nxt = nbrs[0] if nbrs[0] != prev else nbrs[1]
        if nxt == start:
            break
        assert nxt not in visited
        visited.add(nxt)
        prev = cur
        cur = nxt
    assert len(visited) == total_cells


def solve(data: str) -> int:
    solved = solve_grid(data)
    total = 0
    for r, row in enumerate(solved):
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
    ex1_expected = """
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
""".strip().splitlines()
    assert solve_grid(ex1) == ex1_expected
    assert solve(ex1) == 662985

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
    ex3_expected = """
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
""".strip().splitlines()
    assert solve_grid(ex3) == ex3_expected
    assert solve(ex3) == 2663193

    input_path = Path(__file__).resolve().parents[2] / "cache" / "day09_input.txt"
    puzzle_data = input_path.read_text()
    print(solve(puzzle_data))
