import heapq
from collections import deque
from math import prod
from pathlib import Path

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIR_CHARS = ("U", "D", "L", "R")


def simulate(grid: list[str], instructions: str) -> bool:
    rows, cols = len(grid), len(grid[0])
    robots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "@"]
    shelters = {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "S"}
    dir_map = dict(zip(DIR_CHARS, DIRS))

    for ch in instructions:
        dr, dc = dir_map[ch]
        new_robots = []
        for r, c in robots:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                new_robots.append((nr, nc))
            else:
                new_robots.append((r, c))
        if len(set(new_robots)) != len(new_robots):
            return False
        robots = new_robots
    return all(pos in shelters for pos in robots)


def min_broadcast_region(grid: list[str], verify: bool = True) -> int:
    rows, cols = len(grid), len(grid[0])
    robots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "@"]
    k = len(robots)

    moves = []
    pre = []
    goals = []
    ns = []
    single_dists = []
    seen_components = set()

    for rb in robots:
        if rb in seen_components:
            raise ValueError("Multiple robots in the same connected component")
        vis = [rb]
        idx = {rb: 0}
        q = deque([rb])
        goal = None
        while q:
            r, c = q.popleft()
            seen_components.add((r, c))
            if grid[r][c] == "S":
                if goal is not None:
                    raise ValueError("Multiple shelters in the same connected component")
                goal = (r, c)
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in idx:
                    idx[(nr, nc)] = len(vis)
                    vis.append((nr, nc))
                    q.append((nr, nc))
        if goal is None:
            raise ValueError(f"Robot at {rb} cannot reach any shelter")

        n = len(vis)
        ns.append(n)
        mv = [[0] * 4 for _ in range(n)]
        pr = [[[] for _ in range(4)] for _ in range(n)]
        for u, (r, c) in enumerate(vis):
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                v = idx.get((nr, nc), u)
                mv[u][d] = v
                pr[v][d].append(u)
        gid = idx[goal]

        sdist = [-1] * n
        sdist[gid] = 0
        sq = deque([gid])
        while sq:
            v = sq.popleft()
            nd = sdist[v] + 1
            for d in range(4):
                for u in pr[v][d]:
                    if sdist[u] == -1:
                        sdist[u] = nd
                        sq.append(u)

        moves.append(mv)
        pre.append(pr)
        goals.append(gid)
        single_dists.append(sdist)

    # Precompute pairwise exact minimum broadcast distances when k >= 2 and components are moderate
    use_pairs = k >= 2 and all(n <= 150 for n in ns)
    pair_dist = {}
    if use_pairs:
        for i in range(k):
            for j in range(i + 1, k):
                ni, nj = ns[i], ns[j]
                dist = [[-1] * nj for _ in range(ni)]
                gi, gj = goals[i], goals[j]
                dist[gi][gj] = 0
                q = deque([(gi, gj)])
                while q:
                    vi, vj = q.popleft()
                    nd = dist[vi][vj] + 1
                    for d in range(4):
                        for ui in pre[i][vi][d]:
                            for uj in pre[j][vj][d]:
                                if dist[ui][uj] == -1:
                                    dist[ui][uj] = nd
                                    q.append((ui, uj))
                pair_dist[(i, j)] = dist

    def heuristic(state: tuple[int, ...]) -> int:
        if not use_pairs:
            return max(single_dists[i][state[i]] for i in range(k))
        m = 0
        for i in range(k):
            si = state[i]
            for j in range(i + 1, k):
                d = pair_dist[(i, j)][si][state[j]]
                if d == -1:
                    return 10**9
                if d > m:
                    m = d
        return m

    start = tuple([0] * k)
    goal_state = tuple(goals)
    pq = [(heuristic(start), 0, start)]
    best = {start: 0}
    parent: dict[tuple[int, ...], tuple[tuple[int, ...] | None, int]] = {start: (None, -1)}

    while pq:
        _, g, state = heapq.heappop(pq)
        if state == goal_state:
            if verify:
                seq = []
                cur = state
                while parent[cur][0] is not None:
                    prev, d = parent[cur]
                    seq.append(DIR_CHARS[d])
                    cur = prev
                seq.reverse()
                assert simulate(grid, "".join(seq)), "Simulated sequence did not reach all shelters!"
            return g
        if g > best[state]:
            continue
        ng = g + 1
        for d in range(4):
            nxt = tuple(moves[i][state[i]][d] for i in range(k))
            if nxt not in best or ng < best[nxt]:
                h = heuristic(nxt)
                if h >= 10**9:
                    continue
                best[nxt] = ng
                parent[nxt] = (state, d)
                heapq.heappush(pq, (ng + h, ng, nxt))

    raise ValueError("No valid broadcast sequence found")


def solve(data: str) -> int:
    regions = [block.splitlines() for block in data.strip().split("\n\n") if block.strip()]
    return prod(min_broadcast_region(region) for region in regions)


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
    assert simulate(ex_regions[0], "RRRRDLLLLDDDDRRUURRDD")
    assert simulate(ex_regions[1], "DDRRRRDDLLDRDRRR")
    assert simulate(ex_regions[2], "RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD")

    assert min_broadcast_region(ex_regions[0]) == 21
    assert min_broadcast_region(ex_regions[1]) == 16
    assert min_broadcast_region(ex_regions[2]) == 34
    assert solve(EXAMPLE) == 21 * 16 * 34

    input_path = Path("/Users/shafm/PycharmProjects/adventOfCode2026/cache/day10_input.txt")
    answer = solve(input_path.read_text())
    print(answer)
