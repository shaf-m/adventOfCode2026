"""Generate algorithm visualization GIFs for Advent of Code 2026 Days 1–4."""
from __future__ import annotations

from collections import Counter
from math import prod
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
    RAINBOW,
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


def make_day01() -> Path:
    """Day 1: Dusty Shed — Live streaming crate ID frequency histogram (Top 3 & Bottom 3)."""
    ids = [int(x) for x in (CACHE_DIR / "day01_input.txt").read_text().split()]
    total_n = len(ids)
    full_counts = Counter(ids)
    max_freq = max(full_counts.values())

    frames: list[Image.Image] = []
    n_steps = 48
    for step in range(1, n_steps + 1):
        k = int(total_n * (step / n_steps))
        counts = Counter(ids[:k])
        ordered = counts.most_common()
        top_items = ordered[:8]
        bot_items = ordered[-8:][::-1] if len(ordered) >= 8 else ordered[::-1]

        top3 = [x for x, _ in ordered[:3]]
        bot3 = [x for x, _ in ordered[-3:]] if len(ordered) >= 3 else []
        p1_val = prod(top3) if len(top3) == 3 else 0
        p2_val = prod(bot3) if len(bot3) == 3 else 0

        img, draw = new_frame()
        draw_header(
            draw,
            1,
            "Dusty Shed",
            "Streaming Counter(ids) — Top 3 most common vs Bottom 3 least common IDs",
            badge=f"Crates: {k:,}/{total_n:,}",
        )

        # Left card: Top 8 most common
        draw_card(draw, (20, 72, 390, 422), "MOST COMMON IDs (Part 1 = Top 3 Product)")
        f_lbl = font(13, "mono")
        f_num = font(12, "mono")
        for idx, (crate_id, freq) in enumerate(top_items):
            y = 104 + idx * 36
            is_top3 = idx < 3
            bar_col = GOLD if is_top3 else DIM
            txt_col = GOLD if is_top3 else TEXT
            draw.text((34, y + 5), f"#{crate_id:>4}", fill=txt_col, font=f_lbl)
            bar_w = int(215 * (freq / max_freq))
            draw.rounded_rectangle([94, y + 3, 94 + max(4, bar_w), y + 25], radius=4, fill=bar_col)
            draw.text((318, y + 6), f"{freq:>3}x", fill=txt_col, font=f_num)

        draw.text(
            (34, 396),
            f"Top 3: {' × '.join(str(x) for x in top3)}",
            fill=GOLD,
            font=font(12, "mono"),
        )

        # Right card: Bottom 8 least common
        draw_card(draw, (410, 72, 780, 422), "LEAST COMMON IDs (Part 2 = Bottom 3 Product)")
        for idx, (crate_id, freq) in enumerate(bot_items):
            y = 104 + idx * 36
            is_bot3 = idx < 3
            bar_col = CYAN if is_bot3 else DIM
            txt_col = CYAN if is_bot3 else TEXT
            draw.text((424, y + 5), f"#{crate_id:>4}", fill=txt_col, font=f_lbl)
            bar_w = int(215 * (freq / max_freq))
            draw.rounded_rectangle([484, y + 3, 484 + max(4, bar_w), y + 25], radius=4, fill=bar_col)
            draw.text((708, y + 6), f"{freq:>3}x", fill=txt_col, font=f_num)

        draw.text(
            (424, 396),
            f"Bottom 3: {' × '.join(str(x) for x in bot3)}",
            fill=CYAN,
            font=font(12, "mono"),
        )

        draw_footer(draw, f"{p1_val:,}", f"{p2_val:,}", f"{len(counts)} unique IDs")
        frames.append(img)

    return save_gif(frames, "day01.gif", fps=12)


def make_day02() -> Path:
    """Day 2: Fulminating Farmland — Original program vs Greedy max-step rearrangement race."""
    program = (CACHE_DIR / "day02_input.txt").read_text().strip()
    colors = "roygbv"
    cidx = {c: i for i, c in enumerate(colors)}

    # Simulate Part 1
    p1_pos = [0]
    p1_steps = []
    cur = 0
    for ch in program:
        t = cidx[ch]
        d = (t - cur - 1) % 6 + 1
        p1_steps.append((ch, d))
        p1_pos.append(p1_pos[-1] + d)
        cur = t

    # Simulate Part 2 (greedy max step)
    counts = Counter(program)
    p2_pos = [0]
    p2_steps = []
    cur = 0
    for _ in range(len(program)):
        best_c, best_d = -1, -1
        for c in range(6):
            if counts[colors[c]] > 0:
                d = (c - cur - 1) % 6 + 1
                if d > best_d:
                    best_d, best_c = d, c
        ch = colors[best_c]
        counts[ch] -= 1
        p2_steps.append((ch, best_d))
        p2_pos.append(p2_pos[-1] + best_d)
        cur = best_c

    n = len(program)
    max_dist = p2_pos[-1]
    frames: list[Image.Image] = []
    n_frames = 60

    for fi in range(1, n_frames + 1):
        step = int(n * (fi / n_frames))
        d1 = p1_pos[step]
        d2 = p2_pos[step]

        img, draw = new_frame()
        draw_header(
            draw,
            2,
            "Fulminating Farmland",
            "Rainbow waypoint robot: Original order vs Greedy max-step rearrangement",
            badge=f"Step {step}/{n}",
        )

        # Draw both tracks with sliding window of waypoints
        for panel_idx, (label, pos_val, steps_list, y_top, accent) in enumerate(
            [
                ("PART 1 — Original Program", d1, p1_steps, 72, GOLD),
                ("PART 2 — Greedy Max-Distance Rearrangement", d2, p2_steps, 250, GREEN),
            ]
        ):
            draw_card(draw, (20, y_top, 780, y_top + 166), label)

            # Sliding rainbow track around current position
            window = 28
            start_wp = max(0, pos_val - 20)
            track_y = y_top + 78
            x0, x1 = 42, 758
            dx = (x1 - x0) / window

            # Draw last 3 jump arcs
            for k in range(max(0, step - 3), step):
                a_pos = (p1_pos if panel_idx == 0 else p2_pos)[k]
                b_pos = (p1_pos if panel_idx == 0 else p2_pos)[k + 1]
                if a_pos >= start_wp and b_pos <= start_wp + window:
                    ax = x0 + (a_pos - start_wp) * dx
                    bx = x0 + (b_pos - start_wp) * dx
                    arc_h = 12 + (b_pos - a_pos) * 5
                    col = accent if k == step - 1 else DIM
                    draw.arc([ax, track_y - arc_h, bx, track_y + arc_h], 180, 360, fill=col, width=2)

            for w in range(window + 1):
                wp = start_wp + w
                ch = colors[wp % 6]
                cx = x0 + w * dx
                is_robot = wp == pos_val
                r = 8 if is_robot else 5
                draw.ellipse([cx - r, track_y - r, cx + r, track_y + r], fill=RAINBOW[ch])
                if is_robot:
                    draw.ellipse([cx - 12, track_y - 12, cx + 12, track_y + 12], outline=WHITE, width=2)

            # Distance progress bar
            bar_y = y_top + 118
            draw.rounded_rectangle([42, bar_y, 640, bar_y + 22], radius=5, fill=CARD_ALT)
            fill_w = int(598 * (pos_val / max_dist))
            draw.rounded_rectangle([42, bar_y, 42 + max(6, fill_w), bar_y + 22], radius=5, fill=accent)
            last_jump = steps_list[step - 1][1] if step > 0 else 0
            draw.text((654, bar_y + 3), f"{pos_val:>5} (+{last_jump})", fill=accent, font=font(13, "mono"))
            avg = pos_val / max(1, step)
            draw.text((42, y_top + 144), f"Avg step: {avg:.2f} / 6.00", fill=MUTED, font=font(11, "mono"))

        draw_footer(draw, f"{d1:,}", f"{d2:,}", f"Gain: {d2 / max(1, d1):.2f}x")
        frames.append(img)

    return save_gif(frames, "day02.gif", fps=14)


def make_day03() -> Path:
    """Day 3: Foggy Forest — Sweeping axis-aligned (Part 1) and tilted squares (Part 2) on the real tree grid."""
    grid = [line.strip() for line in (CACHE_DIR / "day03_input.txt").read_text().splitlines() if line.strip()]
    rows, cols = len(grid), len(grid[0])
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]

    axis_squares = []
    tilted_squares = []
    n = len(trees)
    for i in range(n):
        r1, c1 = trees[i]
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            dc = c2 - c1
            if dc <= 0:
                continue
            dr = r2 - r1
            if dr > c1 or dr + dc > rows - 1 - r1:
                continue
            r3, c3 = r2 + dc, c2 - dr
            r4, c4 = r1 + dc, c1 - dr
            if 0 <= c3 < cols and grid[r3][c3] == "#" and grid[r4][c4] == "#":
                quad = ((r1, c1), (r2, c2), (r3, c3), (r4, c4))
                if dr == 0:
                    axis_squares.append(quad)
                else:
                    tilted_squares.append(quad)

    # Pre-render static dark forest background
    gx0, gy0, gw, gh = 34, 72, 344, 344
    sx = gw / max(1, cols - 1)
    sy = gh / max(1, rows - 1)

    def to_px(rc: tuple[int, int]) -> tuple[float, float]:
        return (gx0 + rc[1] * sx, gy0 + rc[0] * sy)

    base_map = Image.new("RGB", (WIDTH, HEIGHT), BG)
    bdraw = ImageDraw.Draw(base_map)
    draw_card(bdraw, (20, 64, 392, 424))
    draw_card(bdraw, (408, 64, 780, 424), "SQUARE DETECTOR (O(T^2) Vector Rotation)")
    for r, c in trees:
        px, py = to_px((r, c))
        bdraw.rectangle([px - 1, py - 1, px + 1, py + 1], fill=(42, 74, 64))

    frames: list[Image.Image] = []
    # Phase 1: 24 frames revealing axis-aligned squares; Phase 2: 34 frames revealing tilted squares
    p1_frames = 24
    p2_frames = 34
    total_axis = len(axis_squares)
    total_tilted = len(tilted_squares)

    for fi in range(1, p1_frames + p2_frames + 1):
        img = base_map.copy()
        draw = ImageDraw.Draw(img)

        if fi <= p1_frames:
            phase = "PART 1 — Axis-Aligned Squares"
            n_ax = int(total_axis * (fi / p1_frames))
            n_ti = 0
            active_quad = axis_squares[n_ax - 1] if n_ax > 0 else None
            active_col = GREEN
        else:
            phase = "PART 2 — All Rotated Squares"
            n_ax = total_axis
            n_ti = int(total_tilted * ((fi - p1_frames) / p2_frames))
            active_quad = tilted_squares[n_ti - 1] if n_ti > 0 else None
            active_col = GOLD

        draw_header(
            draw,
            3,
            "Foggy Forest",
            f"Grid {rows}×{cols} ({len(trees):,} trees) — {phase}",
            badge=f"Found: {n_ax + n_ti:,}",
        )

        # Draw accumulated squares faintly (sampled for clean clarity)
        for q in axis_squares[:n_ax:2]:
            pts = [to_px(p) for p in q]
            draw.polygon(pts, outline=(28, 130, 95))
        for q in tilted_squares[:n_ti:4]:
            pts = [to_px(p) for p in q]
            draw.polygon(pts, outline=(120, 105, 45))

        # Highlight the active discovered square brightly
        if active_quad:
            pts = [to_px(p) for p in active_quad]
            draw.polygon(pts, outline=active_col)
            for idx_p in range(4):
                draw.line([pts[idx_p], pts[(idx_p + 1) % 4]], fill=active_col, width=2)
            for px, py in pts:
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=WHITE, outline=active_col)

        # Right panel: live vector geometry breakdown
        draw.text((424, 104), "Given tree pair P1 → P2:", fill=TEXT, font=font(13, "mono"))
        draw.text((424, 128), "  dr = r2 - r1,  dc = c2 - c1", fill=CYAN, font=font(12, "mono"))
        draw.text((424, 150), "Rotate 90° clockwise:", fill=TEXT, font=font(13, "mono"))
        draw.text((424, 174), "  P3 = (r2 + dc, c2 - dr)", fill=GOLD, font=font(12, "mono"))
        draw.text((424, 194), "  P4 = (r1 + dc, c1 - dr)", fill=GOLD, font=font(12, "mono"))
        draw.text((424, 218), "O(1) grid lookup for P3 & P4!", fill=GREEN, font=font(12, "mono"))

        # Progress bars
        draw.text((424, 260), f"Axis-Aligned (Part 1): {n_ax:>4} / {total_axis}", fill=GREEN, font=font(13, "mono"))
        draw.rounded_rectangle([424, 282, 760, 300], radius=5, fill=CARD_ALT)
        draw.rounded_rectangle(
            [424, 282, 424 + max(4, int(336 * n_ax / max(1, total_axis))), 300],
            radius=5,
            fill=GREEN,
        )

        draw.text((424, 320), f"Tilted Squares:        {n_ti:>4} / {total_tilted}", fill=GOLD, font=font(13, "mono"))
        draw.rounded_rectangle([424, 342, 760, 360], radius=5, fill=CARD_ALT)
        if n_ti > 0:
            draw.rounded_rectangle(
                [424, 342, 424 + max(4, int(336 * n_ti / max(1, total_tilted))), 360],
                radius=5,
                fill=GOLD,
            )

        if active_quad:
            (r1, c1), (r2, c2), _, _ = active_quad
            draw.text(
                (424, 384),
                f"Active vector: (dr={r2-r1}, dc={c2-c1})",
                fill=MUTED,
                font=font(12, "mono"),
            )

        draw_footer(draw, f"{n_ax}", f"{n_ax + n_ti}", "Exact O(T^2) sweep")
        frames.append(img)

    return save_gif(frames, "day03.gif", fps=12)


def make_day04() -> Path:
    """Day 4: Perilous Pier — Barcode period testing & bitset conflict sieve."""
    raw = (CACHE_DIR / "day04_input.txt").read_text()
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    full_barcode = "".join(raw.split())

    # Pick an expressive barcode from input for Part 1 visual
    candidates = [ln for ln in lines if 12 <= len(ln) <= 36]
    if candidates:
        sample_bc = max(candidates, key=lambda s: sum(c != "?" for c in s))
    else:
        sample_bc = min(lines, key=lambda s: abs(len(s) - 28))[:32]
    n_s = len(sample_bc)

    # Find exact min period of sample_bc
    sample_p = n_s
    for p in range(1, n_s + 1):
        ok = True
        for r in range(p):
            seen = None
            for i in range(r, n_s, p):
                ch = sample_bc[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        ok = False
                        break
            if not ok:
                break
        if ok:
            sample_p = p
            break

    # Precompute Part 2 bitset conflict array
    n_full = len(full_barcode)
    known = 0
    masks = {c: 0 for c in "roygbv"}
    for i, ch in enumerate(full_barcode):
        if ch != "?":
            b = 1 << i
            known |= b
            masks[ch] |= b
    others = {c: known ^ masks[c] for c in "roygbv"}
    bad = bytearray(n_full)
    for d in range(1, n_full):
        for c in "roygbv":
            if (masks[c] << d) & others[c]:
                bad[d] = 1
                break
    p2_ans = next(p for p in range(1, n_full + 1) if not any(bad[p::p]))

    frames: list[Image.Image] = []
    # Phase 1: test periods 1..sample_p on sample barcode (plus repeated hold)
    periods_to_show = list(range(1, sample_p + 1))
    # Pad frames so Phase 1 is ~24 frames and Phase 2 sieve scan is ~30 frames
    phase1_seq = []
    for p in periods_to_show:
        reps = 4 if p == sample_p else 2
        phase1_seq.extend([p] * reps)

    for p in phase1_seq:
        img, draw = new_frame()
        is_valid = p == sample_p
        draw_header(
            draw,
            4,
            "Perilous Pier",
            "Minimal repeating barcode period — Modular checks & Bitset Conflict Sieve",
            badge=f"Part 1: testing p={p}",
        )
        draw_card(draw, (20, 72, 780, 232), f"PART 1 — Sample Barcode (len={n_s}): Testing Period p = {p}")

        cell_w = min(22, 720 // n_s)
        x0 = (WIDTH - cell_w * n_s) // 2
        y_bc = 114

        # Find conflict pairs at period p
        conflicts = set()
        for r in range(p):
            first = None
            for i in range(r, n_s, p):
                ch = sample_bc[i]
                if ch != "?":
                    if first is None:
                        first = (i, ch)
                    elif first[1] != ch:
                        conflicts.add((first[0], i))

        for i, ch in enumerate(sample_bc):
            cx = x0 + i * cell_w
            col = RAINBOW[ch] if ch in RAINBOW else (48, 56, 82)
            draw.rounded_rectangle([cx + 1, y_bc, cx + cell_w - 2, y_bc + 34], radius=3, fill=col)
            draw.text((cx + 5, y_bc + 10), ch, fill=BG if ch in RAINBOW else MUTED, font=font(12, "mono"))
            # Period boundary ticks
            if i % p == 0 and i > 0:
                draw.line([cx, y_bc - 6, cx, y_bc + 40], fill=GREEN if is_valid else GOLD, width=2)

        for a, b in list(conflicts)[:4]:
            ax = x0 + a * cell_w + cell_w // 2
            bx = x0 + b * cell_w + cell_w // 2
            draw.arc([ax, y_bc + 36, bx, y_bc + 72], 0, 180, fill=RED, width=2)

        status_txt = f"VALID PERIOD p = {p}!" if is_valid else f"CONFLICT at p = {p} ({len(conflicts)} mismatch pairs)"
        draw.text((36, 198), status_txt, fill=GREEN if is_valid else RED, font=font(13, "mono"))

        # Bottom card preview (Part 2 waiting)
        draw_card(draw, (20, 248, 780, 422), f"PART 2 — Concatenated Stream (len={n_full:,}): Bitset Shift Conflict Sieve")
        draw.text(
            (36, 286),
            "bad[d] = any((mask[c] << d) & others[c] for c in 'roygbv')",
            fill=CYAN,
            font=font(13, "mono"),
        )
        draw.text(
            (36, 316),
            "Valid period p iff NO multiple of p is in bad[]  →  not any(bad[p::p])",
            fill=MUTED,
            font=font(12, "mono"),
        )
        draw_footer(draw, "8078 (sum of all lines)", "scanning...", f"{len(lines)} barcodes")
        frames.append(img)

    # Phase 2: Animate scanning p from 1 up to p2_ans (1857) on the bitset conflict matrix
    n_p2_frames = 30
    for fi in range(1, n_p2_frames + 1):
        cur_p = int(p2_ans * (fi / n_p2_frames))
        done = fi == n_p2_frames

        img, draw = new_frame()
        draw_header(
            draw,
            4,
            "Perilous Pier",
            "Part 2: Bitset Conflict Sieve across full concatenated barcode",
            badge=f"p = {cur_p} / {p2_ans}",
        )

        # Keep Part 1 solved summary in top card
        draw_card(draw, (20, 72, 780, 168), f"PART 1 — Solved {len(lines)} Barcodes → Sum = 8,078")
        cell_w = min(22, 720 // n_s)
        x0 = (WIDTH - cell_w * n_s) // 2
        for i, ch in enumerate(sample_bc):
            cx = x0 + i * cell_w
            col = RAINBOW[ch] if ch in RAINBOW else (48, 56, 82)
            draw.rounded_rectangle([cx + 1, 108, cx + cell_w - 2, 138], radius=3, fill=col)
            if i % sample_p == 0 and i > 0:
                draw.line([cx, 104, cx, 142], fill=GREEN, width=2)

        # Bottom card: heatmap of bad[d] for d in 1..2000 + scanning cursor
        draw_card(draw, (20, 184, 780, 422), f"PART 2 — Conflict Map bad[1..2000] (Red = Conflict, Green = Clean p={p2_ans})")
        cols_h = 100
        rows_h = 20
        cw, ch_px = 7, 8
        hx0, hy0 = 48, 224
        for d in range(1, cols_h * rows_h + 1):
            rr = (d - 1) // cols_h
            cc = (d - 1) % cols_h
            px = hx0 + cc * cw
            py = hy0 + rr * ch_px
            if d > cur_p:
                fill = (30, 36, 58)
            elif d == p2_ans and done:
                fill = GREEN
            elif bad[d]:
                fill = (165, 52, 64)
            else:
                fill = (55, 92, 128)
            draw.rectangle([px, py, px + cw - 2, py + ch_px - 2], fill=fill)

        if done:
            rr = (p2_ans - 1) // cols_h
            cc = (p2_ans - 1) % cols_h
            px = hx0 + cc * cw
            py = hy0 + rr * ch_px
            draw.rectangle([px - 3, py - 3, px + cw + 1, py + ch_px + 1], outline=GOLD, width=2)
            draw.text((48, 392), f"★ First conflict-free period: p = {p2_ans} (all multiples clean!)", fill=GREEN, font=font(13, "mono"))
        else:
            draw.text((48, 392), f"Scanning candidate period p = {cur_p} ...", fill=CYAN, font=font(13, "mono"))

        draw_footer(draw, "8078", f"{p2_ans}" if done else "...", f"len={n_full:,}")
        frames.append(img)

    return save_gif(frames, "day04.gif", fps=12)


if __name__ == "__main__":
    make_day01()
    make_day02()
    make_day03()
    make_day04()
