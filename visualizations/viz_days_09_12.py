"""Generate algorithm visualization GIFs for Advent of Code 2026 Days 9–12."""
from __future__ import annotations

from collections import deque
import heapq
import importlib.util
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw

from common import (
    AOC_GREEN,
    BG,
    BORDER,
    CACHE_DIR,
    CARD_ALT,
    CARD_BG,
    CYAN,
    DIM,
    GOLD,
    GREEN,
    HEIGHT,
    MUTED,
    ORANGE,
    PINK,
    PURPLE,
    RED,
    REPO_ROOT,
    TEXT,
    WHITE,
    WIDTH,
    draw_card,
    draw_footer,
    draw_header,
    font,
    new_frame,
    save_gif,
)


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_day09() -> Path:
    """Day 9: Peaceful Parlor — Pipe-loop constraint propagation + Hamiltonian cycle pulse."""
    d9p1 = _load_module("d9p1", REPO_ROOT / "solutions" / "day09" / "part1.py")
    d9p2 = _load_module("d9p2", REPO_ROOT / "solutions" / "day09" / "part2.py")

    raw = (CACHE_DIR / "day09_input.txt").read_text()
    init_grid = [line.strip() for line in raw.strip().splitlines() if line.strip()]
    p1_grid = d9p1.deduce_grid(raw)
    p2_grid = d9p2.solve_grid(raw)

    rows, cols = len(p2_grid), len(p2_grid[0])
    tiles = d9p2.TILES

    # Trace the exact Hamiltonian cycle order in p2_grid for the glowing pulse phase
    start = next((r, c) for r in range(rows) for c in range(cols) if p2_grid[r][c] != "#")
    cycle = [start]
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    prev = None
    cur = start
    while True:
        r, c = cur
        mask = tiles[p2_grid[r][c]]
        nbrs = [(r + dr, c + dc) for flag, (dr, dc) in zip(mask, dirs) if flag]
        nxt = nbrs[0] if nbrs[0] != prev else nbrs[1]
        if nxt == start:
            break
        cycle.append(nxt)
        prev, cur = cur, nxt

    # Classify cells: initial clues, Part 1 deduced, Part 2 subtour+search deduced
    clues = [(r, c) for r in range(rows) for c in range(cols) if init_grid[r][c] in tiles]
    p1_new = [(r, c) for r in range(rows) for c in range(cols) if init_grid[r][c] == "." and p1_grid[r][c] in tiles]
    p2_new = [(r, c) for r in range(rows) for c in range(cols) if p1_grid[r][c] == "." and p2_grid[r][c] in tiles]
    walls = [(r, c) for r in range(rows) for c in range(cols) if init_grid[r][c] == "#"]

    cell = min(340.0 / rows, 340.0 / cols)
    gx0 = 20.0 + (370.0 - cols * cell) / 2.0
    gy0 = 72.0 + (344.0 - rows * cell) / 2.0
    line_w = 2 if cell >= 5 else 1

    def draw_tile(draw: ImageDraw.ImageDraw, r: int, c: int, ch: str, col: tuple[int, int, int], width: int = line_w):
        cx = gx0 + (c + 0.5) * cell
        cy = gy0 + (r + 0.5) * cell
        half = cell / 2.0
        u, d, l, ri = tiles[ch]
        if u:
            draw.line([cx, cy, cx, cy - half], fill=col, width=width)
        if d:
            draw.line([cx, cy, cx, cy + half], fill=col, width=width)
        if l:
            draw.line([cx, cy, cx - half, cy], fill=col, width=width)
        if ri:
            draw.line([cx, cy, cx + half, cy], fill=col, width=width)

    frames: list[Image.Image] = []
    # Phase 1 (20 frames): Part 1 forced propagation; Phase 2 (16 frames): Part 2 subtour/backtracking; Phase 3 (24 frames): Cycle trace
    total_f = 60
    for fi in range(total_f):
        img, draw = new_frame()
        if fi < 20:
            k1 = int(len(p1_new) * ((fi + 1) / 20))
            k2 = 0
            pulse_k = 0
            phase = "Part 1: Degree-2 Edge Propagation"
            badge = f"Deduced {len(clues)+k1}/{len(cycle)}"
        elif fi < 36:
            k1 = len(p1_new)
            k2 = int(len(p2_new) * ((fi - 19) / 16))
            pulse_k = 0
            phase = "Part 2: Union-Find Subtour Elimination"
            badge = f"Loop {len(clues)+k1+k2}/{len(cycle)}"
        else:
            k1 = len(p1_new)
            k2 = len(p2_new)
            pulse_k = int(len(cycle) * ((fi - 35) / 24))
            phase = "Part 2: Verified Single Hamiltonian Loop"
            badge = f"Trace {int(pulse_k/len(cycle)*100)}%"

        draw_header(draw, 9, "Peaceful Parlor", f"{rows}×{cols} Pipe Loop — {phase}", badge=badge)
        draw_card(draw, (20, 66, 396, 424))
        draw_card(draw, (410, 66, 780, 424), "CONSTRAINT PROPAGATION & LOOP STATS")

        # Walls
        for r, c in walls:
            px, py = gx0 + c * cell, gy0 + r * cell
            draw.rectangle([px, py, max(px, px + cell - 1), max(py, py + cell - 1)], fill=(54, 62, 92))

        # Initial clues
        for r, c in clues:
            draw_tile(draw, r, c, init_grid[r][c], CYAN, width=line_w)

        # Part 1 deduced
        for r, c in p1_new[:k1]:
            draw_tile(draw, r, c, p1_grid[r][c], GREEN, width=line_w)

        # Part 2 deduced
        for r, c in p2_new[:k2]:
            draw_tile(draw, r, c, p2_grid[r][c], PURPLE, width=line_w)

        # Golden Hamiltonian cycle trace
        if pulse_k > 0:
            for r, c in cycle[:pulse_k]:
                draw_tile(draw, r, c, p2_grid[r][c], GOLD, width=line_w)
            hr, hc = cycle[min(pulse_k - 1, len(cycle) - 1)]
            hx = gx0 + (hc + 0.5) * cell
            hy = gy0 + (hr + 0.5) * cell
            draw.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=WHITE, outline=GOLD)

        # Right panel stats
        draw.text((426, 106), f"Grid size: {rows}×{cols} ({len(cycle)} pipe cells)", fill=TEXT, font=font(12, "mono"))
        draw.text((426, 134), f"● Initial clues:        {len(clues):>4}", fill=CYAN, font=font(12, "mono"))
        draw.text((426, 158), f"● Part 1 forced edges:  {k1:>4} / {len(p1_new)}", fill=GREEN, font=font(12, "mono"))
        draw.text((426, 182), f"● Part 2 DSU + search:  {k2:>4} / {len(p2_new)}", fill=PURPLE, font=font(12, "mono"))
        draw.text((426, 206), f"● Obstacles (#):        {len(walls):>4}", fill=MUTED, font=font(12, "mono"))

        draw.text((426, 248), "Key Invariants:", fill=GOLD, font=font(12, "mono"))
        draw.text((426, 270), "1. Every non-# cell has degree 2", fill=TEXT, font=font(11, "mono"))
        draw.text((426, 290), "2. DSU forbids premature sub-cycles", fill=TEXT, font=font(11, "mono"))
        draw.text((426, 310), "3. Single closed Hamiltonian loop", fill=TEXT, font=font(11, "mono"))

        pct = (len(clues) + k1 + k2) / len(cycle)
        draw.text((426, 352), f"Grid Solved: {pct*100:.1f}%", fill=GOLD if pct == 1 else GREEN, font=font(13, "mono"))
        draw.rounded_rectangle([426, 376, 760, 396], radius=5, fill=CARD_ALT)
        draw.rounded_rectangle([426, 376, 426 + max(6, int(334 * pct)), 396], radius=5, fill=GOLD if pulse_k > 0 else GREEN)

        draw_footer(draw, "8037864807", "8717485859", "DSU + Backtracking")
        frames.append(img)

    return save_gif(frames, "day09.gif", fps=12)


def make_day10() -> Path:
    """Day 10: Icy Expanse — Synchronized multi-robot A* broadcast maze navigation."""
    raw = (CACHE_DIR / "day10_input.txt").read_text()
    regions = [block.splitlines() for block in raw.strip().split("\n\n") if block.strip()]

    # Pick a region with 3-4 robots and good maze size
    def find_optimal_broadcast(grid: list[str]) -> tuple[str, list[list[tuple[int, int]]]]:
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        dchars = ("U", "D", "L", "R")
        rows, cols = len(grid), len(grid[0])
        robots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "@"]
        k = len(robots)

        moves, pre, goals, ns, sdists = [], [], [], [], []
        for rb in robots:
            vis = [rb]
            idx = {rb: 0}
            q = deque([rb])
            goal = None
            while q:
                r, c = q.popleft()
                if grid[r][c] == "S":
                    goal = (r, c)
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in idx:
                        idx[(nr, nc)] = len(vis)
                        vis.append((nr, nc))
                        q.append((nr, nc))
            n = len(vis)
            ns.append(n)
            mv = [[0] * 4 for _ in range(n)]
            pr = [[[] for _ in range(4)] for _ in range(n)]
            for u, (r, c) in enumerate(vis):
                for d, (dr, dc) in enumerate(dirs):
                    v = idx.get((r + dr, c + dc), u)
                    mv[u][d] = v
                    pr[v][d].append(u)
            gid = idx[goal]
            sd = [-1] * n
            sd[gid] = 0
            sq = deque([gid])
            while sq:
                v = sq.popleft()
                for d in range(4):
                    for u in pr[v][d]:
                        if sd[u] == -1:
                            sd[u] = sd[v] + 1
                            sq.append(u)
            moves.append(mv)
            pre.append(pr)
            goals.append(gid)
            sdists.append(sd)

        pair_dist = {}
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

        def h(st):
            m = 0
            for i in range(k):
                for j in range(i + 1, k):
                    d = pair_dist[(i, j)][st[i]][st[j]]
                    if d == -1:
                        return 10**9
                    if d > m:
                        m = d
            return m

        start = tuple([0] * k)
        goal_st = tuple(goals)
        pq = [(h(start), 0, start)]
        best = {start: 0}
        parent = {start: (None, -1)}
        while pq:
            _, g, st = heapq.heappop(pq)
            if st == goal_st:
                seq = []
                cur = st
                while parent[cur][0] is not None:
                    prv, d = parent[cur]
                    seq.append(dchars[d])
                    cur = prv
                seq.reverse()
                cmd = "".join(seq)
                # Simulate positions
                pos_hist = [list(robots)]
                dmap = dict(zip(dchars, dirs))
                cur_r = list(robots)
                for ch in cmd:
                    dr, dc = dmap[ch]
                    nxt_r = []
                    for r, c in cur_r:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                            nxt_r.append((nr, nc))
                        else:
                            nxt_r.append((r, c))
                    cur_r = nxt_r
                    pos_hist.append(list(cur_r))
                return cmd, pos_hist
            if g > best[st]:
                continue
            for d in range(4):
                nxt = tuple(moves[i][st[i]][d] for i in range(k))
                if nxt not in best or g + 1 < best[nxt]:
                    hv = h(nxt)
                    if hv < 10**9:
                        best[nxt] = g + 1
                        parent[nxt] = (st, d)
                        heapq.heappush(pq, (g + 1 + hv, g + 1, nxt))
        raise RuntimeError("No path")

    # Select a region that fits nicely and has a crisp 20–55 step optimal broadcast
    chosen = regions[0]
    for reg in regions:
        if len(reg) >= 8 and len(reg[0]) >= 20:
            chosen = reg
            break

    cmd, pos_hist = find_optimal_broadcast(chosen)
    rows, cols = len(chosen), len(chosen[0])
    shelters = [(r, c) for r in range(rows) for c in range(cols) if chosen[r][c] == "S"]
    robot_colors = [CYAN, PINK, GOLD, GREEN, ORANGE, PURPLE]

    cell = min(720 // cols, 230 // rows)
    gx0 = (WIDTH - cols * cell) // 2
    gy0 = 96 + (246 - rows * cell) // 2

    frames: list[Image.Image] = []
    # Subsample if cmd > 65 steps, else show every single step!
    total_steps = len(cmd)
    if total_steps <= 60:
        step_indices = list(range(total_steps + 1))
    else:
        step_indices = [int(total_steps * i / 56) for i in range(57)]

    for si in step_indices:
        img, draw = new_frame()
        cur_cmd = cmd[si - 1] if si > 0 else "START"
        in_shelter = sum(1 for p in pos_hist[si] if p in shelters)

        draw_header(
            draw,
            10,
            "Icy Expanse",
            "Part 2: Pairwise-Heuristic A* Synchronized Multi-Robot Broadcast",
            badge=f"Step {si}/{total_steps} [{cur_cmd}]",
        )
        draw_card(draw, (20, 68, 780, 356), f"SYNCHRONIZED BROADCAST MAZE ({len(pos_hist[0])} Robots → {len(shelters)} Shelters)")

        # Draw maze cells
        for r in range(rows):
            for c in range(cols):
                px = gx0 + c * cell
                py = gy0 + r * cell
                ch = chosen[r][c]
                if ch == "#":
                    draw.rectangle([px, py, px + cell - 1, py + cell - 1], fill=(38, 48, 78))
                else:
                    draw.rectangle([px, py, px + cell - 1, py + cell - 1], fill=(16, 20, 38))
                if ch == "S":
                    draw.rounded_rectangle(
                        [px + 2, py + 2, px + cell - 3, py + cell - 3],
                        radius=4,
                        fill=(22, 68, 56),
                        outline=GREEN,
                        width=2,
                    )

        # Draw robot trails + current positions
        for ri in range(len(pos_hist[0])):
            col = robot_colors[ri % len(robot_colors)]
            trail = [pos_hist[t][ri] for t in range(max(0, si - 12), si + 1)]
            for t_idx in range(len(trail) - 1):
                r1, c1 = trail[t_idx]
                r2, c2 = trail[t_idx + 1]
                draw.line(
                    [
                        gx0 + c1 * cell + cell // 2,
                        gy0 + r1 * cell + cell // 2,
                        gx0 + c2 * cell + cell // 2,
                        gy0 + r2 * cell + cell // 2,
                    ],
                    fill=col,
                    width=2,
                )
            rr, cc = pos_hist[si][ri]
            cx = gx0 + cc * cell + cell // 2
            cy = gy0 + rr * cell + cell // 2
            rad = max(4, cell // 3)
            draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col, outline=WHITE, width=2)

        # Bottom command tape card
        draw_card(draw, (20, 362, 780, 426), f"BROADCAST TAPE — Sheltered: {in_shelter}/{len(pos_hist[0])}")
        tape_str = cmd[:si] + "▸" + cmd[si:]
        if len(tape_str) > 68:
            lo = max(0, si - 34)
            tape_str = ("…" if lo > 0 else "") + tape_str[lo : lo + 66]
        draw.text((36, 390), tape_str, fill=GOLD if si == total_steps else CYAN, font=font(13, "mono"))

        draw_footer(draw, "39,055,785,984", "821,887,500", f"{len(regions)} regions solved")
        frames.append(img)

    return save_gif(frames, "day10.gif", fps=10)


def make_day11() -> Path:
    """Day 11: Sprawling Warehouse — Backward preimage interval splitting from target acc=2026."""
    d11p2 = _load_module("d11p2", REPO_ROOT / "solutions" / "day11" / "part2.py")
    raw = (CACHE_DIR / "day11_input.txt").read_text()
    instructions = d11p2.parse_instructions(raw)

    # Record interval states stepping backward through every instruction
    history: list[tuple[int, str, list[tuple[int, int]]]] = []
    intervals = [(2026, 2026)]
    history.append((len(instructions), "Target: acc == 2026", list(intervals)))

    for idx_rev, ((op_type, val), cond) in enumerate(reversed(instructions), 1):
        step_num = len(instructions) - idx_rev
        desc = f"acc = acc + {val}" if op_type == "add" else f"acc = {val} - acc"
        if cond:
            desc += f" if acc {cond[0]} {cond[1]}"
        next_iv = []
        if cond is None:
            if op_type == "add":
                next_iv = [(l - val, r - val) for l, r in intervals]
            else:
                next_iv = [(val - r, val - l) for l, r in intervals]
        else:
            cmp_op, thresh = cond
            if cmp_op == "<":
                for l, r in intervals:
                    if max(l, thresh) <= r:
                        next_iv.append((max(l, thresh), r))
                hi = thresh - 1
                for l, r in intervals:
                    nl, nr = (l - val, min(r - val, hi)) if op_type == "add" else (val - r, min(val - l, hi))
                    if nl <= nr:
                        next_iv.append((nl, nr))
            else:
                for l, r in intervals:
                    if l <= min(r, thresh):
                        next_iv.append((l, min(r, thresh)))
                lo = thresh + 1
                for l, r in intervals:
                    nl, nr = (max(l - val, lo), r - val) if op_type == "add" else (max(val - r, lo), val - l)
                    if nl <= nr:
                        next_iv.append((nl, nr))
        intervals = d11p2.merge_intervals(next_iv)
        history.append((step_num, desc, list(intervals)))

    # Signed log transform for clean visualization across huge dynamic range
    def slog(x: int) -> float:
        return math.copysign(math.log10(abs(x) + 1.0), x)

    all_vals = [x for _, _, ivs in history for l, r in ivs for x in (l, r)]
    min_s = min(slog(x) for x in all_vals)
    max_s = max(slog(x) for x in all_vals)

    def to_x(v: int) -> float:
        return 46 + (slog(v) - min_s) / max(1e-6, max_s - min_s) * 708

    # Sample ~54 frames across history
    n_h = len(history)
    if n_h <= 56:
        idxs = list(range(n_h))
    else:
        idxs = [int((n_h - 1) * i / 54) for i in range(55)]

    frames: list[Image.Image] = []
    for hi in idxs:
        step_num, desc, ivs = history[hi]
        valid_cnt = sum(r - l + 1 for l, r in ivs)
        prog = hi / max(1, n_h - 1)

        img, draw = new_frame()
        draw_header(
            draw,
            11,
            "Sprawling Warehouse",
            "Part 2: Exact Reverse Preimage Interval Splitting & Merging",
            badge=f"Instr {step_num}/{len(instructions)}",
        )

        # Top card: Waterfall of recent interval layers
        draw_card(draw, (20, 68, 780, 304), "VALID PREIMAGE INTERVALS (Signed Log Scale — Stepping Backward)")
        draw.text((36, 98), f"Reversing: {desc}", fill=CYAN, font=font(13, "mono"))

        # Show last 8 history snapshots as stacked bands (auto-scaled per visible window for rich detail)
        band_start = max(0, hi - 7)
        band_snaps = [history[k][2] for k in range(band_start, hi + 1)]
        win_vals = [x for b_ivs in band_snaps for l, r in b_ivs[:: max(1, len(b_ivs) // 350)] for x in (l, r)]
        w_lo = min(win_vals) if win_vals else 0
        w_hi = max(win_vals) if win_vals else 1
        if w_hi == w_lo:
            w_lo -= 100
            w_hi += 100

        def to_wx(v: int) -> float:
            return max(46.0, min(754.0, 46.0 + (v - w_lo) / (w_hi - w_lo) * 708.0))

        for bi, b_ivs in enumerate(band_snaps):
            by = 132 + bi * 20
            is_cur = bi == len(band_snaps) - 1
            col = GOLD if is_cur else (48, 138, 152)
            draw.line([46, by + 6, 754, by + 6], fill=(28, 34, 58), width=1)
            step_iv = max(1, len(b_ivs) // 350)
            for l, r in b_ivs[::step_iv]:
                x1, x2 = to_wx(l), to_wx(r)
                draw.rectangle([x1, by, max(x1 + 3, x2), by + 11], fill=col)

        # Bottom card: Growth metrics
        draw_card(draw, (20, 316, 780, 424), "PREIMAGE CARDINALITY & INTERVAL COUNT")
        draw.text((36, 348), f"Disjoint intervals: {len(ivs):,}", fill=PURPLE, font=font(14, "mono"))
        draw.text((320, 348), f"Valid starting values: {valid_cnt:,}", fill=GREEN, font=font(14, "mono"))

        # Progress bar
        draw.rounded_rectangle([36, 384, 760, 404], radius=5, fill=CARD_ALT)
        draw.rounded_rectangle([36, 384, 36 + max(6, int(724 * prog)), 404], radius=5, fill=GOLD)

        draw_footer(draw, "20,182,272", f"{valid_cnt:,}", f"Reversing {len(instructions)} ops")
        frames.append(img)

    return save_gif(frames, "day11.gif", fps=12)


def make_day12() -> Path:
    """Day 12: Unfathomable Workshop — Recursive fractal rooms & portal Dijkstra DP across levels 0..8."""
    d12p1 = _load_module("d12p1", REPO_ROOT / "solutions" / "day12" / "part1.py")
    raw = (CACHE_DIR / "day12_input.txt").read_text()
    rec_map, mun_map = d12p1.parse_rooms(raw)
    k = len(next(iter(rec_map.values())))
    mid = k // 2

    # Compute exact level-by-level L->R shortest distance & shortest path cells in Room "T"
    dists = d12p1.compute_mundane_dists(mun_map)
    level_stats: list[tuple[int, int, list[tuple[int, int]]]] = []
    # Level 0 (mundane Room T)
    level_stats.append((0, dists["T"]["L"]["R"], [(mid, c) for c in range(k)]))

    for level in range(1, 10):
        new_dists = {}
        t_path_cells: list[tuple[int, int]] = []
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

            outer = [("T", mid, (0, mid, "T")), ("R", mid, (mid, k - 1, "R")), ("B", mid, (k - 1, mid, "B")), ("L", mid, (mid, 0, "L"))]
            nd_room = {"T": {}, "R": {}, "B": {}, "L": {}}
            for side, _, u in outer:
                dist = {u: 0}
                prev = {}
                pq = [(0, u)]
                while pq:
                    d_cur, cur = heapq.heappop(pq)
                    if d_cur > dist[cur]:
                        continue
                    for nxt, w in adj.get(cur, ()):
                        nd = d_cur + w
                        if nd < dist.get(nxt, 10**30):
                            dist[nxt] = nd
                            prev[nxt] = cur
                            heapq.heappush(pq, (nd, nxt))
                for s2, _, u2 in outer:
                    if u2 in dist and s2 != side:
                        nd_room[side][s2] = dist[u2]
                        if name == "T" and side == "L" and s2 == "R":
                            cur_n = u2
                            cells = []
                            while cur_n in prev:
                                cells.append((cur_n[0], cur_n[1]))
                                cur_n = prev[cur_n]
                            cells.append((u[0], u[1]))
                            cells.reverse()
                            # Deduplicate consecutive same cells
                            t_path_cells = []
                            for rc in cells:
                                if not t_path_cells or t_path_cells[-1] != rc:
                                    t_path_cells.append(rc)
            new_dists[name] = nd_room
        dists = new_dists
        level_stats.append((level, dists["T"]["L"]["R"], t_path_cells))

    # Color map for room types
    room_names = sorted(rec_map.keys())
    palette = [CYAN, PURPLE, GREEN, ORANGE, PINK, GOLD, (96, 165, 250), (248, 113, 113)]
    room_col = {rm: palette[i % len(palette)] for i, rm in enumerate(room_names)}

    t_grid = rec_map["T"]
    max_log_d = math.log10(level_stats[-1][1] + 1)

    frames: list[Image.Image] = []
    # 5 frames per expansion level (levels 0..9 -> 50 frames)
    for lvl_idx, (lvl, dist_val, path_cells) in enumerate(level_stats):
        for sub in range(5):
            k_path = max(1, int(len(path_cells) * ((sub + 1) / 5.0)))
            img, draw = new_frame()
            draw_header(
                draw,
                12,
                "Unfathomable Workshop",
                f"Recursive Fractal Room Expansion — Portal-to-Portal Dijkstra DP (k={k})",
                badge=f"Expansion Level {lvl}/9",
            )

            # Left card: Room "T" k x k sub-room grid + glowing L->R shortest path
            draw_card(draw, (20, 68, 396, 424), f'ROOM "T" — {k}×{k} Sub-Room Portal Graph')
            cell = 300 // k
            gx0 = 20 + (376 - k * cell) // 2
            gy0 = 104 + (304 - k * cell) // 2

            for r in range(k):
                for c in range(k):
                    px, py = gx0 + c * cell, gy0 + r * cell
                    rm = t_grid[r][c]
                    rc = room_col[rm]
                    bg_c = (rc[0] // 4, rc[1] // 4, rc[2] // 4)
                    draw.rounded_rectangle([px + 2, py + 2, px + cell - 3, py + cell - 3], radius=5, fill=bg_c, outline=rc, width=1)
                    if cell >= 28:
                        draw.text((px + cell // 2 - 4, py + cell // 2 - 7), rm, fill=rc, font=font(13, "mono"))

            # Draw active shortest path L -> R
            for pi in range(k_path - 1):
                r1, c1 = path_cells[pi]
                r2, c2 = path_cells[pi + 1]
                draw.line(
                    [
                        gx0 + c1 * cell + cell // 2,
                        gy0 + r1 * cell + cell // 2,
                        gx0 + c2 * cell + cell // 2,
                        gy0 + r2 * cell + cell // 2,
                    ],
                    fill=GOLD,
                    width=4,
                )
            for r, c in path_cells[:k_path]:
                cx, cy = gx0 + c * cell + cell // 2, gy0 + r * cell + cell // 2
                draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=WHITE, outline=GOLD, width=2)

            # L and R entry/exit markers
            ly = gy0 + mid * cell + cell // 2
            draw.text((gx0 - 16, ly - 8), "L", fill=GREEN, font=font(14, "mono"))
            draw.text((gx0 + k * cell + 6, ly - 8), "R", fill=PINK, font=font(14, "mono"))

            # Right card: Exponential distance growth chart across levels 0..9
            draw_card(draw, (410, 68, 780, 424), "SHORTEST L→R DISTANCE BY EXPANSION LEVEL (log10)")
            bar_x0 = 460
            bar_max_w = 290
            for bi in range(lvl_idx + 1):
                blvl, bdist, _ = level_stats[bi]
                by = 104 + bi * 28
                bw = int(bar_max_w * (math.log10(bdist + 1) / max_log_d))
                col = GOLD if bi == lvl_idx else CYAN
                draw.text((424, by + 3), f"L{blvl}", fill=col, font=font(12, "mono"))
                draw.rounded_rectangle([bar_x0, by + 2, bar_x0 + max(8, bw), by + 20], radius=4, fill=col)
                draw.text((bar_x0 + 6, by + 4), f"{bdist:,}", fill=BG if bw > 140 else TEXT, font=font(10, "mono"))

            draw.text((424, 392), f"Final Answer: {dist_val:,}", fill=GOLD, font=font(13, "mono"))

            draw_footer(draw, f"{dist_val:,}", "0 (24/24 ★ Complete!)", f"{len(room_names)} room templates")
            frames.append(img)

    return save_gif(frames, "day12.gif", fps=10)


if __name__ == "__main__":
    make_day09()
    make_day10()
    make_day11()
    make_day12()
