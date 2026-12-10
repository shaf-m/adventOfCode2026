from collections import deque
from math import prod
from pathlib import Path


def min_instructions_region(grid: list[str]) -> int:
    rows, cols = len(grid), len(grid[0])
    robots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "@"]
    shelters = {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "S"}

    total = 0
    for start in robots:
        dist = {start: 0}
        q = deque([start])
        found = None
        while q:
            r, c = q.popleft()
            if (r, c) in shelters:
                found = dist[(r, c)]
                break
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    q.append((nr, nc))
        if found is None:
            raise ValueError(f"Robot at {start} cannot reach any shelter")
        total += found
    return total


def solve(data: str) -> int:
    regions = [block.splitlines() for block in data.strip().split("\n\n") if block.strip()]
    return prod(min_instructions_region(region) for region in regions)


EXAMPLE = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""


if __name__ == "__main__":
    ex_regions = [block.splitlines() for block in EXAMPLE.strip().split("\n\n")]
    assert min_instructions_region(ex_regions[0]) == 28
    assert min_instructions_region(ex_regions[1]) == 36
    assert min_instructions_region(ex_regions[2]) == 48
    assert solve(EXAMPLE) == 48384

    input_path = Path("/Users/shafm/PycharmProjects/adventOfCode2026/cache/day10_input.txt")
    answer = solve(input_path.read_text())
    print(answer)
