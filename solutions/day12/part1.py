import heapq
import re
from collections import deque


def parse_rooms(data: str):
    rooms_raw = re.findall(
        r'Room "(.)":\n\n(.*?)\n\n(.*?)(?=\n\nRoom |\Z)', data.strip(), re.S
    )
    rec_map = {}
    mun_map = {}
    for name, rec, mun in rooms_raw:
        rec_map[name] = rec.splitlines()
        mun_map[name] = mun.splitlines()
    return rec_map, mun_map


def compute_mundane_dists(mun_map):
    dists = {}
    for name, g in mun_map.items():
        n = len(g)
        m = n // 2
        portals = {"T": (0, m), "R": (m, n - 1), "B": (n - 1, m), "L": (m, 0)}
        assert all(g[r][c] == "." for r, c in portals.values()), f"Expected openings at midpoints in {name}"
        d = {}
        for k1, s in portals.items():
            q = deque([(s[0], s[1], 0)])
            seen = {s: 0}
            while q:
                r, c, dist = q.popleft()
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and g[nr][nc] == "." and (nr, nc) not in seen:
                        seen[(nr, nc)] = dist + 1
                        q.append((nr, nc, dist + 1))
            d[k1] = {k2: seen[p2] for k2, p2 in portals.items() if p2 in seen and k1 != k2}
        dists[name] = d
    return dists


def solve_expansions(data: str, expansions: int) -> int:
    rec_map, mun_map = parse_rooms(data)
    dists = compute_mundane_dists(mun_map)
    k = len(next(iter(rec_map.values())))
    mid = k // 2

    for level in range(1, expansions + 2):
        new_dists = {}
        for name, grid in rec_map.items():
            adj = {}
            for r in range(k):
                for c in range(k):
                    rm = grid[r][c]
                    for s1, dmap in dists[rm].items():
                        u = (r, c, s1)
                        lst = adj.setdefault(u, [])
                        for s2, w in dmap.items():
                            lst.append(((r, c, s2), w))
                    if c + 1 < k:
                        adj.setdefault((r, c, "R"), []).append(((r, c + 1, "L"), 1))
                        adj.setdefault((r, c + 1, "L"), []).append(((r, c, "R"), 1))
                    if r + 1 < k:
                        adj.setdefault((r, c, "B"), []).append(((r + 1, c, "T"), 1))
                        adj.setdefault((r + 1, c, "T"), []).append(((r, c, "B"), 1))

            outer = []
            for i in range(k):
                outer.append(("T", i, (0, i, "T")))
                outer.append(("R", i, (i, k - 1, "R")))
                outer.append(("B", i, (k - 1, i, "B")))
                outer.append(("L", i, (i, 0, "L")))

            nd_room = {"T": {}, "R": {}, "B": {}, "L": {}}
            for side, idx, u in outer:
                dist = {u: 0}
                pq = [(0, u)]
                while pq:
                    d_cur, cur = heapq.heappop(pq)
                    if d_cur > dist[cur]:
                        continue
                    for nxt, w in adj.get(cur, ()):
                        nd = d_cur + w
                        if nd < dist.get(nxt, 10**30):
                            dist[nxt] = nd
                            heapq.heappush(pq, (nd, nxt))
                for s2, i2, u2 in outer:
                    if u2 in dist and (s2, i2) != (side, idx):
                        assert idx == mid and i2 == mid, (
                            f"Non-midpoint active portal at level {level} in {name}: {(side, idx)} -> {(s2, i2)}"
                        )
                        nd_room[side][s2] = dist[u2]
            new_dists[name] = nd_room
        dists = new_dists

    return dists["T"]["L"]["R"]


def solve(data: str) -> int:
    return solve_expansions(data, 8)


EXAMPLE = '''Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##'''


if __name__ == "__main__":
    assert solve_expansions(EXAMPLE, 0) == 40
    assert solve(EXAMPLE) == 19472200
    with open("/Users/shafm/PycharmProjects/adventOfCode2026/cache/day12_input.txt") as f:
        puzzle_input = f.read()
    ans = solve(puzzle_input)
    print(ans)
