from pathlib import Path


def solve(data: str) -> int:
    grid = [line.strip() for line in data.strip().splitlines() if line.strip()]
    if not grid:
        return 0
    rows = len(grid)
    cols = len(grid[0])

    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]
    n = len(trees)

    count = 0
    for i in range(n):
        r1, c1 = trees[i]
        max_dr = c1
        max_r_sum = rows - 1 - r1
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            dc = c2 - c1
            if dc <= 0:
                continue
            dr = r2 - r1
            if dr > max_dr:
                break
            if dr + dc > max_r_sum:
                continue
            r3 = r2 + dc
            c3 = c2 - dr
            if 0 <= c3 < cols and grid[r3][c3] == "#" and grid[r1 + dc][c1 - dr] == "#":
                count += 1
    return count


def _run_tests() -> None:
    examples_1 = [
        """
        #...#
        .....
        .....
        .....
        #...#
        """,
        """
        .#...
        ....#
        .....
        #....
        ...#.
        """,
        """
        ..#..
        .....
        #...#
        .....
        ..#..
        """,
        """
        ....#..
        .......
        #......
        .......
        ......#
        .......
        ..#....
        """,
    ]
    for ex in examples_1:
        assert solve(ex) == 1, f"Expected 1, got {solve(ex)} for:\n{ex}"

    examples_6 = [
        """
        #..#..#
        .......
        .......
        #..#..#
        .......
        .......
        #..#..#
        """,
        """
        ..#....
        ....#..
        .#....#
        ...#...
        #....#.
        ..#....
        ....#..
        """,
    ]
    for ex in examples_6:
        assert solve(ex) == 6, f"Expected 6, got {solve(ex)} for:\n{ex}"

    ex_5 = """
    #.###
    .##.#
    ##.##
    .#.#.
    .##.#
    """
    assert solve(ex_5) == 5, f"Expected 5, got {solve(ex_5)}"

    ex_196 = "\n".join(["#######"] * 7)
    assert solve(ex_196) == 196, f"Expected 196, got {solve(ex_196)}"


if __name__ == "__main__":
    _run_tests()
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day03_input.txt"
    data = input_path.read_text()
    print(solve(data))
