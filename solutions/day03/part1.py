from pathlib import Path


def solve(data: str) -> int:
    grid = [line.strip() for line in data.strip().splitlines() if line.strip()]
    if not grid:
        return 0
    rows = len(grid)
    cols = len(grid[0])

    row_trees = [
        [c for c, ch in enumerate(row) if ch == "#"]
        for row in grid
    ]

    count = 0
    for r in range(rows):
        trees = row_trees[r]
        n = len(trees)
        for i in range(n):
            c1 = trees[i]
            for j in range(i + 1, n):
                c2 = trees[j]
                d = c2 - c1
                r2 = r + d
                if r2 >= rows:
                    break
                if grid[r2][c1] == "#" and grid[r2][c2] == "#":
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
        .#..#
        .....
        .....
        .#..#
        .....
        """,
        """
        .....
        .....
        .##..
        .##..
        .....
        """,
        """
        #.###
        .##.#
        ##.##
        .#.#.
        .##.#
        """,
    ]
    for ex in examples_1:
        assert solve(ex) == 1, f"Expected 1, got {solve(ex)} for:\n{ex}"

    examples_2 = [
        """
        #..#
        .##.
        .##.
        #..#
        """,
        """
        #...#
        .....
        ..#.#
        .....
        #.#.#
        """,
        """
        #...#..
        .......
        ..#...#
        .......
        #...#..
        .......
        ..#...#
        """,
        """
        .##..
        .##.#
        .....
        #.##.
        ..##.
        """,
    ]
    for ex in examples_2:
        assert solve(ex) == 2, f"Expected 2, got {solve(ex)} for:\n{ex}"

    ex_5 = """
    #.#.#
    .....
    #.#.#
    .....
    #.#.#
    """
    assert solve(ex_5) == 5

    ex_30 = """
    #####
    #####
    #####
    #####
    #####
    """
    assert solve(ex_30) == 30


if __name__ == "__main__":
    _run_tests()
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day03_input.txt"
    data = input_path.read_text()
    print(solve(data))
