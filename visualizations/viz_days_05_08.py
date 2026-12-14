"""Generate algorithm visualization GIFs for Advent of Code 2026 Days 5–8."""
from __future__ import annotations

from collections import defaultdict, deque
from fractions import Fraction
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


def make_day05() -> Path:
    """Day 5: Rhythmic Factory — Calculator BFS state-space expansion across 0..9999."""
    raw = (CACHE_DIR / "day05_input.txt").read_text()
    buttons = re.findall(r"\[([^\]]+)\]", raw)

    def apply_btn(val: int, btn: str, cap: bool = True) -> int:
        if btn == "oct":
            nxt = int(format(val, "o"))
        elif btn == "bksp":
            nxt = val // 10
        elif btn.startswith("*"):
            nxt = val * int(btn[1:])
        elif btn.startswith("/"):
            nxt = val // int(btn[1:])
        elif "->" in btn:
            a, b = btn.split("->", 1)
            nxt = int(str(val).replace(a, b))
        else:
            nxt = int(btn) if val == 0 else int(str(val) + btn)
        if cap and nxt > 9999:
            return val
        return nxt

    # Part 1 exact depth-3 sum
    seen_p1 = {0}
    fr = {0}
    for _ in range(3):
        nfr = set()
        for v in fr:
            for b in buttons:
                nv = apply_btn(v, b, cap=False)
                if nv not in seen_p1:
                    seen_p1.add(nv)
                    nfr.add(nv)
        fr = nfr
    p1_ans = sum(seen_p1)

    # Part 2 BFS by depth
    depth: dict[int, int] = {0: 0}
    layers: list[list[int]] = [[0]]
    q = deque([0])
    while q:
        v = q.popleft()
        d = depth[v]
        for b in buttons:
            nv = apply_btn(v, b, cap=True)
            if nv not in depth:
                depth[nv] = d + 1
                if len(layers) <= d + 1:
                    layers.append([])
                layers[d + 1].append(nv)
                q.append(nv)

    max_d = len(layers) - 1
    p2_ans = sum(depth.keys())

    # Depth color palette
    def depth_color(d: int) -> tuple[int, int, int]:
        if d <= 3:
            return GOLD
        t = min(1.0, (d - 3) / max(1, max_d - 3))
        if t < 0.33:
            u = t / 0.33
            return (int(52 + (56 - 52) * u), int(211 + (189 - 211) * u), int(153 + (248 - 153) * u))
        if t < 0.66:
            u = (t - 0.33) / 0.33
            return (int(56 + (167 - 56) * u), int(189 + (139 - 189) * u), int(248 + (250 - 248) * u))
        u = (t - 0.66) / 0.34
        return (int(167 + (244 - 167) * u), int(139 + (114 - 139) * u), int(250 + (182 - 250) * u))

    frames: list[Image.Image] = []
    # Show every depth from 0 to max_d (compress tail if >45 depths)
    if max_d <= 48:
        show_depths = list(range(0, max_d + 1))
    else:
        show_depths = list(range(0, 14)) + [
            int(14 + (max_d - 14) * i / 34) for i in range(1, 35)
        ]

    # Build cumulative pixel map of 100x100 grid (3x3 px per cell = 300x300)
    gx0, gy0 = 42, 102
    cell = 3
    cum_counts = []
    running = 0
    for lyr in layers:
        running += len(lyr)
        cum_counts.append(running)

    for cur_d in show_depths:
        img, draw = new_frame()
        draw_header(
            draw,
            5,
            "Rhythmic Factory",
            "Calculator BFS state-space flood across 0..9,999 (100×100 grid)",
            badge=f"BFS Depth {cur_d}/{max_d}",
        )
        draw_card(draw, (20, 68, 376, 424), "REACHABLE VALUES 0..9,999 (Gold = Depth ≤ 3)")

        # Draw 100x100 heatmap
        draw.rectangle([gx0 - 1, gy0 - 1, gx0 + 300, gy0 + 300], fill=(18, 20, 38), outline=BORDER)
        cur_sum = 0
        cur_count = 0
        for d in range(cur_d + 1):
            col = WHITE if d == cur_d and cur_d > 0 else depth_color(d)
            for v in layers[d]:
                cur_sum += v
                cur_count += 1
                r, c = divmod(v, 100)
                px = gx0 + c * cell
                py = gy0 + r * cell
                draw.rectangle([px, py, px + cell - 1, py + cell - 1], fill=col)

        # Right card: Buttons + BFS Frontier Curve
        draw_card(draw, (392, 68, 780, 424), "CALCULATOR BUTTONS & BFS FRONTIER")
        n_cols_btn = 4 if len(buttons) > 6 else 3
        btn_w = 82 if n_cols_btn == 4 else 108
        btn_dx = 88 if n_cols_btn == 4 else 118
        for idx, b in enumerate(buttons):
            bx = 408 + (idx % n_cols_btn) * btn_dx
            by = 98 + (idx // n_cols_btn) * 32
            active = idx == (cur_d % len(buttons))
            draw.rounded_rectangle(
                [bx, by, bx + btn_w, by + 24],
                radius=5,
                fill=CARD_ALT,
                outline=GOLD if active else BORDER,
                width=2 if active else 1,
            )
            draw.text((bx + 6, by + 5), f"[{b}]", fill=GOLD if active else CYAN, font=font(11, "mono"))

        # Layer size bar chart
        n_btn_rows = (len(buttons) + n_cols_btn - 1) // n_cols_btn
        chart_label_y = 98 + n_btn_rows * 32 + 6
        chart_y0, chart_y1 = chart_label_y + 18, 358
        chart_x0, chart_x1 = 412, 760
        draw.rectangle([chart_x0, chart_y0, chart_x1, chart_y1], fill=(18, 22, 42), outline=BORDER)
        draw.text((414, chart_label_y), "States discovered per BFS depth:", fill=MUTED, font=font(11, "mono"))
        max_layer = max(len(l) for l in layers) or 1
        bar_w = max(2, (chart_x1 - chart_x0 - 8) // max(1, max_d + 1))
        for d in range(min(cur_d + 1, max_d + 1)):
            h = int((chart_y1 - chart_y0 - 10) * (len(layers[d]) / max_layer))
            bx = chart_x0 + 4 + d * bar_w
            if bx + bar_w <= chart_x1 - 2:
                draw.rectangle([bx, chart_y1 - 4 - h, bx + max(1, bar_w - 1), chart_y1 - 4], fill=depth_color(d))

        draw.text((414, 368), f"Reachable: {cur_count:,} / 10,000 ({cur_count/100:.1f}%)", fill=TEXT, font=font(13, "mono"))
        draw.text((414, 392), f"Running sum: {cur_sum:,}", fill=GREEN, font=font(13, "mono"))

        draw_footer(draw, f"{p1_ans:,}", f"{cur_sum:,}", f"Depth {cur_d} (+{len(layers[cur_d])})")
        frames.append(img)

    return save_gif(frames, "day05.gif", fps=12)


def make_day06() -> Path:
    """Day 6: Obscured Airfield — Graph-to-grid dual-corner BFS unfolding + D4 alignment."""
    raw = (CACHE_DIR / "day06_input.txt").read_text()
    adj: dict[int, set[int]] = defaultdict(set)
    for line in raw.strip().splitlines():
        if "-" in line:
            left, right = line.split("-")
            u = int(left)
            for p in right.split(","):
                v = int(p)
                adj[u].add(v)
                adj[v].add(u)

    def bfs(start: int) -> dict[int, int]:
        dist = {start: 0}
        q = deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist

    n = round(len(adj) ** 0.5)
    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    c0 = corners[0]
    d0 = bfs(c0)
    c1 = [c for c in corners[1:] if d0[c] == n - 1][0]
    d1 = bfs(c1)

    grid: dict[tuple[int, int], int] = {}
    pos: dict[int, tuple[int, int]] = {}
    for u in adj:
        r = (d0[u] + d1[u] - (n - 1)) // 2
        c = (d0[u] - d1[u] + (n - 1)) // 2
        grid[(r, c)] = u
        pos[u] = (r, c)

    mid = n // 2
    center_id = grid[(mid, mid)]

    # Find D4 transform matching anchors {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    d4 = [
        lambda r, c: (r, c),
        lambda r, c: (r, -c),
        lambda r, c: (-r, c),
        lambda r, c: (-r, -c),
        lambda r, c: (c, r),
        lambda r, c: (c, -r),
        lambda r, c: (-c, r),
        lambda r, c: (-c, -r),
    ]
    best_pos = {}
    for tr in d4:
        tx1, ty1 = tr(*pos[1])
        dx, dy = anchors[1][0] - tx1, anchors[1][1] - ty1
        if all((tr(*pos[k])[0] + dx, tr(*pos[k])[1] + dy) == tgt for k, tgt in anchors.items()):
            for u, (r, c) in pos.items():
                tx, ty = tr(r, c)
                best_pos[u] = (tx + dx, ty + dy)
            break

    q_coord = best_pos[2026]

    # Deterministic scrambled initial positions on a circle/ring
    nodes = sorted(adj.keys())
    cx_box, cy_box = 212, 246
    rad = 148
    init_xy: dict[int, tuple[float, float]] = {}
    for i, u in enumerate(nodes):
        ang = 2 * math.pi * ((u * 2654435761) % len(nodes)) / len(nodes)
        rr = rad * (0.28 + 0.72 * (((u * 97) % 100) / 100.0))
        init_xy[u] = (cx_box + rr * math.cos(ang), cy_box + rr * math.sin(ang))

    # Grid pixel coordinates (unfolded)
    gx0, gy0, gsize = 54, 88, 316
    step = gsize / max(1, n - 1)
    grid_xy = {u: (gx0 + pos[u][1] * step, gy0 + pos[u][0] * step) for u in nodes}

    # Aligned pixel coordinates (after D4)
    min_x = min(p[0] for p in best_pos.values())
    max_x = max(p[0] for p in best_pos.values())
    min_y = min(p[1] for p in best_pos.values())
    max_y = max(p[1] for p in best_pos.values())
    aligned_xy = {
        u: (
            gx0 + (best_pos[u][0] - min_x) / max(1, max_x - min_x) * gsize,
            gy0 + (best_pos[u][1] - min_y) / max(1, max_y - min_y) * gsize,
        )
        for u in nodes
    }

    # Sample edges for clean fast rendering
    edges = [(u, v) for u in nodes for v in adj[u] if u < v]
    sample_edges = edges[::4]

    frames: list[Image.Image] = []
    # Phase 1 (26 frames): Unfold scrambled graph -> exact n x n grid using dual-corner BFS
    # Phase 2 (12 frames): Hold & spotlight center node (Part 1 = 700)
    # Phase 3 (22 frames): Apply D4 symmetry alignment -> spotlight anchors 1,2,3 & node 2026 (Part 2 = 34,50)
    total_f = 60
    for fi in range(total_f):
        img, draw = new_frame()
        if fi < 26:
            t = fi / 25.0
            ease = t * t * (3 - 2 * t)
            cur_xy = {
                u: (
                    init_xy[u][0] + (grid_xy[u][0] - init_xy[u][0]) * ease,
                    init_xy[u][1] + (grid_xy[u][1] - init_xy[u][1]) * ease,
                )
                for u in nodes
            }
            phase_title = "Phase 1: Dual-Corner BFS Grid Unfolding"
            badge = f"Unfolding {int(ease*100)}%"
            show_center = ease > 0.9
            show_d4 = False
        elif fi < 38:
            cur_xy = grid_xy
            phase_title = f"Phase 2: Center Cell ({mid},{mid}) = Node {center_id}"
            badge = f"Center = {center_id}"
            show_center = True
            show_d4 = False
        else:
            t = (fi - 38) / 21.0
            ease = t * t * (3 - 2 * t)
            cur_xy = {
                u: (
                    grid_xy[u][0] + (aligned_xy[u][0] - grid_xy[u][0]) * ease,
                    grid_xy[u][1] + (aligned_xy[u][1] - grid_xy[u][1]) * ease,
                )
                for u in nodes
            }
            phase_title = "Phase 3: D4 Dihedral Alignment to Anchors 1, 2, 3"
            badge = f"Node 2026 → {q_coord[0]},{q_coord[1]}"
            show_center = False
            show_d4 = True

        draw_header(draw, 6, "Obscured Airfield", f"{n}×{n} Grid Graph ({len(nodes):,} nodes) — {phase_title}", badge=badge)
        draw_card(draw, (20, 68, 404, 424))
        draw_card(draw, (418, 68, 780, 424), "RECONSTRUCTION PIPELINE")

        # Draw edges faintly
        for u, v in sample_edges:
            draw.line([cur_xy[u], cur_xy[v]], fill=(32, 46, 76), width=1)

        # Draw nodes colored by BFS distance from c0
        max_dist = 2 * (n - 1)
        for u in nodes:
            px, py = cur_xy[u]
            ratio = d0[u] / max(1, max_dist)
            col = (int(56 + 180 * ratio), int(189 - 80 * ratio), int(248 - 100 * ratio))
            draw.rectangle([px - 1, py - 1, px + 1, py + 1], fill=col)

        # Highlight corners
        for c_id in corners:
            px, py = cur_xy[c_id]
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=ORANGE, outline=WHITE)

        if show_center:
            px, py = cur_xy[center_id]
            draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=GOLD, outline=WHITE, width=2)

        if show_d4:
            for aid in (1, 2, 3):
                px, py = cur_xy[aid]
                draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=CYAN, outline=WHITE, width=2)
            px, py = cur_xy[2026]
            draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=GREEN, outline=WHITE, width=2)

        # Right panel explanation
        draw.text((434, 104), "1. Find 4 corners (degree == 2)", fill=ORANGE, font=font(12, "mono"))
        draw.text((434, 128), "2. BFS from 2 adjacent corners:", fill=CYAN, font=font(12, "mono"))
        draw.text((434, 148), "   r = (d0 + d1 - (n-1)) / 2", fill=TEXT, font=font(12, "mono"))
        draw.text((434, 168), "   c = (d0 - d1 + (n-1)) / 2", fill=TEXT, font=font(12, "mono"))
        draw.text((434, 202), f"3. Center ({mid},{mid}): Node {center_id}", fill=GOLD if show_center else MUTED, font=font(12, "mono"))
        draw.text((434, 236), "4. Test 8 symmetries of D4:", fill=GREEN if show_d4 else MUTED, font=font(12, "mono"))
        draw.text((434, 258), "   Anchor 1 → (47, 30)", fill=CYAN if show_d4 else DIM, font=font(12, "mono"))
        draw.text((434, 278), "   Anchor 2 → (29, 59)", fill=CYAN if show_d4 else DIM, font=font(12, "mono"))
        draw.text((434, 298), "   Anchor 3 → (56, 35)", fill=CYAN if show_d4 else DIM, font=font(12, "mono"))
        draw.text((434, 336), f"★ Query Node 2026:", fill=GREEN if show_d4 else DIM, font=font(13, "mono"))
        draw.text((434, 358), f"   Coords = ({q_coord[0]}, {q_coord[1]})", fill=WHITE if show_d4 else DIM, font=font(14, "mono"))

        draw_footer(draw, f"{center_id}", f"{q_coord[0]},{q_coord[1]}", f"{n}×{n} lattice")
        frames.append(img)

    return save_gif(frames, "day06.gif", fps=12)


def make_day07() -> Path:
    """Day 7: Lava Flows — Constraint propagation + sparse Gaussian Elimination (RREF) on 2D landmarks."""
    raw = (CACHE_DIR / "day07_input.txt").read_text()
    known: dict[str, tuple[int, int]] = {}
    from_eqs = []
    btw_eqs = []
    all_eqs = []

    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            known[m.group(1)] = (int(m.group(2)), int(m.group(3)))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            from_eqs.append((m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
            all_eqs.append(({m.group(1): 1, m.group(4): -1}, int(m.group(2)), int(m.group(3))))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            btw_eqs.append((m.group(1), m.group(2), m.group(3)))
            c = defaultdict(int)
            c[m.group(1)] += 2
            c[m.group(2)] -= 1
            c[m.group(3)] -= 1
            all_eqs.append((dict(c), 0, 0))

    # Track discovery waves for Part 1 propagation
    waves: list[tuple[str, list[str], list[tuple[str, str, str]]]] = [("Anchors", list(known.keys()), [])]
    sim_known = dict(known)
    changed = True
    while changed:
        changed = False
        new_nodes = []
        new_edges = []
        for yv, dx, dy, xv in from_eqs:
            if xv in sim_known and yv not in sim_known:
                sim_known[yv] = (sim_known[xv][0] + dx, sim_known[xv][1] + dy)
                new_nodes.append(yv)
                new_edges.append((xv, yv, "from"))
                changed = True
            elif yv in sim_known and xv not in sim_known:
                sim_known[xv] = (sim_known[yv][0] - dx, sim_known[yv][1] - dy)
                new_nodes.append(xv)
                new_edges.append((yv, xv, "from"))
                changed = True
        for zv, xv, yv in btw_eqs:
            if xv in sim_known and yv in sim_known and zv not in sim_known:
                sim_known[zv] = ((sim_known[xv][0] + sim_known[yv][0]) // 2, (sim_known[xv][1] + sim_known[yv][1]) // 2)
                new_nodes.append(zv)
                new_edges.append((xv, zv, "btw"))
                new_edges.append((yv, zv, "btw"))
                changed = True
            elif zv in sim_known and xv in sim_known and yv not in sim_known:
                sim_known[yv] = (2 * sim_known[zv][0] - sim_known[xv][0], 2 * sim_known[zv][1] - sim_known[xv][1])
                new_nodes.append(yv)
                new_edges.append((zv, yv, "btw"))
                changed = True
            elif zv in sim_known and yv in sim_known and xv not in sim_known:
                sim_known[xv] = (2 * sim_known[zv][0] - sim_known[yv][0], 2 * sim_known[zv][1] - sim_known[yv][1])
                new_nodes.append(xv)
                new_edges.append((zv, xv, "btw"))
                changed = True
        if new_nodes:
            waves.append((f"Wave {len(waves)}", new_nodes, new_edges))

    # Solve remaining coupled component (containing X) via RREF to get coordinates of X and its neighbors
    reduced = []
    for coeffs, rx, ry in all_eqs:
        rem = {}
        frx, fry = Fraction(rx), Fraction(ry)
        for v, c in coeffs.items():
            if v in sim_known:
                frx -= c * sim_known[v][0]
                fry -= c * sim_known[v][1]
            else:
                rem[v] = Fraction(c)
        if rem:
            reduced.append((rem, frx, fry))

    adj_c: dict[str, set[str]] = defaultdict(set)
    for c, _, _ in reduced:
        vs = list(c)
        for u in vs:
            adj_c[u].update(vs)
    comp = {"X"}
    st = ["X"]
    while st:
        u = st.pop()
        for v in adj_c[u]:
            if v not in comp:
                comp.add(v)
                st.append(v)

    vars_list = sorted(comp)
    idx = {v: i for i, v in enumerate(vars_list)}
    rows_rref = [({idx[v]: c for v, c in ce.items()}, rx, ry) for ce, rx, ry in reduced if any(v in comp for v in ce)]
    pivots = {}
    r = 0
    for c in range(len(vars_list)):
        piv = next((rr for rr in range(r, len(rows_rref)) if c in rows_rref[rr][0]), None)
        if piv is None:
            continue
        rows_rref[r], rows_rref[piv] = rows_rref[piv], rows_rref[r]
        prow, prx, pry = rows_rref[r]
        div = prow[c]
        prow = {j: val / div for j, val in prow.items()}
        prx /= div
        pry /= div
        rows_rref[r] = (prow, prx, pry)
        for rr in range(len(rows_rref)):
            if rr == r or c not in rows_rref[rr][0]:
                continue
            rrow, rrx, rry = rows_rref[rr]
            fac = rrow[c]
            for j, val in prow.items():
                nv = rrow.get(j, Fraction(0)) - fac * val
                if nv:
                    rrow[j] = nv
                else:
                    rrow.pop(j, None)
            rrx -= fac * prx
            rry -= fac * pry
            rows_rref[rr] = (rrow, rrx, rry)
        pivots[c] = r
        r += 1

    rref_solved: dict[str, tuple[int, int]] = {}
    for v, i in idx.items():
        if i in pivots:
            trow, trx, try_ = rows_rref[pivots[i]]
            if list(trow.keys()) == [i] and trx.denominator == 1 and try_.denominator == 1:
                rref_solved[v] = (int(trx), int(try_))

    all_coords = {**sim_known, **rref_solved}
    xs = [p[0] for p in all_coords.values()]
    ys = [p[1] for p in all_coords.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    def to_px(pt: tuple[int, int]) -> tuple[float, float]:
        px = 44 + (pt[0] - min_x) / max(1, max_x - min_x) * 430
        py = 96 + (pt[1] - min_y) / max(1, max_y - min_y) * 300
        return (px, py)

    shovel_pt = all_coords["SHOVEL"]
    x_pt = all_coords["X"]

    # Sample wave indices so animation is ~52 frames
    n_waves = len(waves)
    if n_waves <= 34:
        wave_steps = list(range(1, n_waves + 1))
    else:
        wave_steps = [max(1, int(n_waves * i / 34)) for i in range(1, 35)]

    frames: list[Image.Image] = []
    # Phase 1: Propagation waves up to SHOVEL
    for ws in wave_steps:
        img, draw = new_frame()
        shown_nodes = set()
        shown_edges = []
        for wi in range(ws):
            shown_nodes.update(waves[wi][1])
            shown_edges.extend(waves[wi][2])

        draw_header(
            draw,
            7,
            "Lava Flows",
            "Part 1: Iterative Constraint Propagation (+dx,+dy vectors & midpoints)",
            badge=f"Wave {ws}/{n_waves}",
        )
        draw_card(draw, (20, 68, 496, 424), "2D LANDMARK COORDINATE PLANE")
        draw_card(draw, (510, 68, 780, 424), "SOLVER STATUS")

        for u, v, kind in shown_edges[-180:]:
            col = (40, 120, 95) if kind == "from" else (95, 70, 145)
            draw.line([to_px(all_coords[u]), to_px(all_coords[v])], fill=col, width=1)

        for name in shown_nodes:
            px, py = to_px(all_coords[name])
            col = CYAN if name in known else GREEN
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=col)

        if "SHOVEL" in shown_nodes:
            px, py = to_px(shovel_pt)
            draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=GOLD, outline=WHITE, width=2)
            draw.text((px + 10, py - 8), "SHOVEL", fill=GOLD, font=font(12, "mono"))

        draw.text((526, 106), f"Known landmarks: {len(shown_nodes)}", fill=GREEN, font=font(13, "mono"))
        draw.text((526, 134), f"Initial anchors: {len(known)}", fill=CYAN, font=font(12, "mono"))
        draw.text((526, 160), f"Coupled RREF vars: {len(comp)}", fill=PURPLE, font=font(12, "mono"))
        draw.text((526, 200), "Legend:", fill=MUTED, font=font(12, "mono"))
        draw.text((526, 222), "● Anchor (given)", fill=CYAN, font=font(11, "mono"))
        draw.text((526, 242), "● Propagated node", fill=GREEN, font=font(11, "mono"))
        draw.text((526, 262), "─ Offset (+dx,+dy)", fill=(60, 175, 135), font=font(11, "mono"))
        draw.text((526, 282), "─ Midpoint (between)", fill=PURPLE, font=font(11, "mono"))
        draw.text((526, 302), "● SHOVEL (Part 1)", fill=GOLD, font=font(11, "mono"))
        draw.text((526, 322), "● X via RREF (Part 2)", fill=PINK, font=font(11, "mono"))

        draw_footer(
            draw,
            f"{shovel_pt[0]},{shovel_pt[1]}" if "SHOVEL" in shown_nodes else "propagating...",
            "pending RREF...",
            f"{len(all_eqs)} equations",
        )
        frames.append(img)

    # Phase 2 (18 frames): Sparse RREF resolves coupled component and locates X
    rref_names = list(rref_solved.keys())
    for fi in range(1, 19):
        k_rref = int(len(rref_names) * (fi / 18))
        img, draw = new_frame()
        draw_header(
            draw,
            7,
            "Lava Flows",
            f"Part 2: Exact Sparse Gaussian Elimination (RREF) over {len(comp)} coupled variables",
            badge=f"RREF {int(fi/18*100)}%",
        )
        draw_card(draw, (20, 68, 496, 424), "2D LANDMARK COORDINATE PLANE")
        draw_card(draw, (510, 68, 780, 424), "SPARSE RREF SOLVER")

        for name, pt in sim_known.items():
            px, py = to_px(pt)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(42, 92, 82))

        for name in rref_names[:k_rref]:
            px, py = to_px(rref_solved[name])
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=PURPLE)

        # SHOVEL + X
        spx, spy = to_px(shovel_pt)
        draw.ellipse([spx - 6, spy - 6, spx + 6, spy + 6], fill=GOLD, outline=WHITE, width=2)
        draw.text((spx + 9, spy - 8), "SHOVEL", fill=GOLD, font=font(11, "mono"))

        if fi >= 14:
            xpx, xpy = to_px(x_pt)
            draw.ellipse([xpx - 8, xpy - 8, xpx + 8, xpy + 8], fill=PINK, outline=WHITE, width=2)
            draw.text((xpx - 22, xpy - 22), "★ X", fill=PINK, font=font(13, "mono"))

        draw.text((526, 108), f"Propagation stalled:", fill=MUTED, font=font(12, "mono"))
        draw.text((526, 128), f"  {len(comp)} coupled unknowns", fill=PURPLE, font=font(12, "mono"))
        draw.text((526, 162), "Exact Rational RREF:", fill=TEXT, font=font(12, "mono"))
        draw.text((526, 184), f"  Pivots resolved: {k_rref}/{len(rref_names)}", fill=CYAN, font=font(12, "mono"))
        draw.text((526, 224), "Target SHOVEL:", fill=GOLD, font=font(12, "mono"))
        draw.text((526, 244), f"  ({shovel_pt[0]}, {shovel_pt[1]})", fill=WHITE, font=font(13, "mono"))
        draw.text((526, 280), "Target X (Part 2):", fill=PINK, font=font(12, "mono"))
        draw.text(
            (526, 300),
            f"  ({x_pt[0]}, {x_pt[1]})" if fi >= 14 else "  eliminating...",
            fill=WHITE if fi >= 14 else MUTED,
            font=font(13, "mono"),
        )

        draw_footer(draw, f"{shovel_pt[0]},{shovel_pt[1]}", f"{x_pt[0]},{x_pt[1]}" if fi >= 14 else "...", "Exact Fraction RREF")
        frames.append(img)

    return save_gif(frames, "day07.gif", fps=12)


def make_day08() -> Path:
    """Day 8: Word Pass — Logarithmic triangular-index fold-back from 10^14 into the seed."""
    raw = (CACHE_DIR / "day08_input.txt").read_text()
    fields = {}
    for ln in raw.strip().splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            fields[k.strip()] = v.strip()
    seed = fields["Seed"]
    start = int(fields["Password start"])
    length = int(fields["Password length"])

    def trace_idx(idx: int) -> list[int]:
        chain = [idx]
        sl = len(seed)
        while idx >= sl:
            x = idx - sl
            n = (math.isqrt(8 * x + 1) + 1) // 2
            d = x - (n * (n - 1)) // 2
            idx = 2 * n - 2 - d
            chain.append(idx)
        return chain

    # Part 1 password
    p1_chars = "".join(seed[trace_idx(start - 1 + i)[-1]] for i in range(length))
    # Part 2 traces (100 trillion offset)
    offset = 100_000_000_000_000
    p2_traces = [trace_idx(start + offset - 1 + i) for i in range(length)]
    p2_chars = "".join(seed[tr[-1]] for tr in p2_traces)

    max_log = math.log10(p2_traces[-1][0] + 1)

    def x_from_idx(idx: int) -> float:
        return 46 + (math.log10(idx + 1) / max_log) * 708

    frames: list[Image.Image] = []
    # Animate decoding each of the 16 characters of Part 2 (3 frames per char = 48 frames)
    for ci in range(length):
        tr = p2_traces[ci]
        for sub in range(3):
            prog = (sub + 1) / 3.0
            k_hops = max(2, int(len(tr) * prog))
            decoded_so_far = p2_chars[: ci + (1 if sub == 2 else 0)]

            img, draw = new_frame()
            draw_header(
                draw,
                8,
                "Word Pass",
                "O(log N) triangular-number index fold-back from 10^14 → seed",
                badge=f"Char {ci+1}/{length} ({len(tr)-1} hops)",
            )

            # Top card: Logarithmic number line with glowing fold-back arcs
            draw_card(draw, (20, 68, 780, 278), f"BACKWARD JUMP CASCADE — Start Index = {tr[0]:,}")
            axis_y = 228
            draw.line([46, axis_y, 754, axis_y], fill=BORDER, width=2)
            for exp in range(0, 15, 2):
                tx = x_from_idx(10**exp)
                draw.line([tx, axis_y - 5, tx, axis_y + 5], fill=MUTED, width=1)
                lbl = "1" if exp == 0 else f"10^{exp}"
                draw.text((tx - 12, axis_y + 10), lbl, fill=MUTED, font=font(10, "mono"))

            # Draw arcs for hops 0..k_hops-2
            for h in range(k_hops - 1):
                a, b = tr[h], tr[h + 1]
                x1, x2 = x_from_idx(b), x_from_idx(a)
                span = max(8.0, x2 - x1)
                arc_h = min(110.0, 16.0 + span * 0.28)
                col = GOLD if h == k_hops - 2 else CYAN
                draw.arc([x1, axis_y - arc_h, x2, axis_y + arc_h], 180, 360, fill=col, width=2 if h == k_hops - 2 else 1)
                draw.ellipse([x1 - 3, axis_y - 3, x1 + 3, axis_y + 3], fill=col)

            cur_node = tr[k_hops - 1]
            cx = x_from_idx(cur_node)
            draw.ellipse([cx - 6, axis_y - 6, cx + 6, axis_y + 6], fill=GREEN if k_hops == len(tr) else GOLD, outline=WHITE, width=2)
            draw.text(
                (46, 102),
                "n = (isqrt(8x + 1) + 1) // 2    →    idx = 2n - 2 - (x - n(n-1)/2)",
                fill=CYAN,
                font=font(12, "mono"),
            )
            draw.text(
                (46, 126),
                f"Current index: {cur_node:,}" + (f"  →  seed[{cur_node}] = '{seed[cur_node]}'" if cur_node < len(seed) else ""),
                fill=GREEN if cur_node < len(seed) else GOLD,
                font=font(13, "mono"),
            )

            # Bottom card: Decoded 16-character password slots
            draw_card(draw, (20, 294, 780, 424), f"DECODED PASSWORD (Offset = +100,000,000,000,000)")
            slot_w = 42
            sx0 = (WIDTH - slot_w * length) // 2
            for s_i in range(length):
                sx = sx0 + s_i * slot_w
                filled = s_i < len(decoded_so_far)
                is_cur = s_i == ci
                draw.rounded_rectangle(
                    [sx + 2, 336, sx + slot_w - 4, 386],
                    radius=6,
                    fill=CARD_ALT if is_cur else (20, 26, 48),
                    outline=GOLD if is_cur else (GREEN if filled else BORDER),
                    width=2 if is_cur else 1,
                )
                ch_disp = decoded_so_far[s_i] if filled else "?"
                draw.text(
                    (sx + 13, 349),
                    ch_disp,
                    fill=GREEN if filled else DIM,
                    font=font(20, "mono"),
                )

            draw.text((46, 396), f"Part 1 (offset 0): {p1_chars}", fill=MUTED, font=font(12, "mono"))
            draw_footer(draw, p1_chars, decoded_so_far.ljust(length, "·"), f"Seed len: {len(seed)}")
            frames.append(img)

    return save_gif(frames, "day08.gif", fps=12)


if __name__ == "__main__":
    make_day05()
    make_day06()
    make_day07()
    make_day08()
