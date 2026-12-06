from collections import defaultdict, deque
from pathlib import Path


def parse_graph(data: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in data.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = int(left)
        for part in right.split(","):
            v = int(part)
            adj[u].add(v)
            adj[v].add(u)
    return adj


def bfs(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        d = dist[u] + 1
        for v in adj[u]:
            if v not in dist:
                dist[v] = d
                q.append(v)
    return dist


def reconstruct_grid(adj: dict[int, set[int]]) -> tuple[int, dict[tuple[int, int], int]]:
    total = len(adj)
    n = round(total ** 0.5)
    assert n * n == total, f"Vertex count {total} is not a square"
    assert n % 2 == 1, f"Grid size {n} is not odd"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    c0 = corners[0]
    d0 = bfs(adj, c0)
    assert len(d0) == total, "Graph is not connected"

    # Opposite corner is at distance 2*(n-1); adjacent corners are at distance n-1
    adj_corners = [c for c in corners[1:] if d0[c] == n - 1]
    assert len(adj_corners) == 2, f"Expected 2 adjacent corners, got {len(adj_corners)}"
    c1 = adj_corners[0]
    d1 = bfs(adj, c1)

    grid: dict[tuple[int, int], int] = {}
    for u in adj:
        r_num = d0[u] + d1[u] - (n - 1)
        c_num = d0[u] - d1[u] + (n - 1)
        assert r_num % 2 == 0 and c_num % 2 == 0
        r, c = r_num // 2, c_num // 2
        assert 0 <= r < n and 0 <= c < n
        assert (r, c) not in grid
        grid[(r, c)] = u

    assert len(grid) == total
    return n, grid


def solve(data: str) -> int:
    adj = parse_graph(data)
    n, grid = reconstruct_grid(adj)
    mid = n // 2
    return grid[(mid, mid)]


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


if __name__ == "__main__":
    assert solve(EXAMPLE) == 6
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day06_input.txt"
    answer = solve(input_path.read_text())
    print(f"Part 1: {answer}")
