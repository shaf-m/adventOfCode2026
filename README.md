# Advent of Code 2026 — Autonomous Agentic Solution Pipeline

This repository contains fully automated solutions for **Advent of Code 2026** (December 1–12), solved, verified, submitted, and pushed unattended every night by an autonomous **Google Antigravity** scheduled agent.

---

## Algorithm Visualizations (Days 1–12)

Every day's solver and core algorithm is visualized directly against the real puzzle inputs (`visualizations/generate_all.py`):

| Day 01 — Dusty Shed | Day 02 — Fulminating Farmland |
| :---: | :---: |
| ![Day 1](assets/visualizations/day01.gif)<br/>**Frequency Counting** ([P1](solutions/day01/part1.py) · [P2](solutions/day01/part2.py) · [Q](solutions/day01/question.txt))<br/><sub>Tallies crate IDs in $O(N)$ with `collections.Counter`, then multiplies the 3 most frequent IDs (P1) and 3 least frequent IDs (P2).</sub> | ![Day 2](assets/visualizations/day02.gif)<br/>**Modular Simulation & Greedy Rearrangement** ([P1](solutions/day02/part1.py) · [P2](solutions/day02/part2.py) · [Q](solutions/day02/question.txt))<br/><sub>Computes cyclic distance `(target - curr - 1) % 6 + 1` along `roygbv` (P1), then greedily groups colors in descending distance order from `curr` to maximize every jump (P2).</sub> |

| Day 03 — Foggy Forest | Day 04 — Perilous Pier |
| :---: | :---: |
| ![Day 3](assets/visualizations/day03.gif)<br/>**$O(T^2)$ Vector Rotation & $O(1)$ Grid Lookup** ([P1](solutions/day03/part1.py) · [P2](solutions/day03/part2.py) · [Q](solutions/day03/question.txt))<br/><sub>Iterates over tree pairs `(r1,c1) → (r2,c2)`, rotates `(dr,dc)` by 90° clockwise to derive the other two corners, and checks both in $O(1)$—axis-aligned only (P1) and all rotated squares (P2).</sub> | ![Day 4](assets/visualizations/day04.gif)<br/>**Modular Period Testing & Bitset Conflict Sieve** ([P1](solutions/day04/part1.py) · [P2](solutions/day04/part2.py) · [Q](solutions/day04/question.txt))<br/><sub>Finds the shortest wildcard-compatible period per barcode (P1), then scales to the full 20k-char stream using per-color bitmasks `(mask[c] << d) & others[c]` and a multiple sieve `not any(bad[p::p])` (P2).</sub> |

| Day 05 — Rhythmic Factory | Day 06 — Obscured Airfield |
| :---: | :---: |
| ![Day 5](assets/visualizations/day05.gif)<br/>**Depth-Limited & Full State-Space BFS** ([P1](solutions/day05/part1.py) · [P2](solutions/day05/part2.py) · [Q](solutions/day05/question.txt))<br/><sub>Treats calculator values as graph nodes and buttons (`*`, `/`, `oct`, `bksp`, `a->b`) as edges; explores 3-press reachability (P1) and floods the entire `0..9,999` reachable component via BFS (P2).</sub> | ![Day 6](assets/visualizations/day06.gif)<br/>**Dual-Corner BFS Unfolding & $D_4$ Alignment** ([P1](solutions/day06/part1.py) · [P2](solutions/day06/part2.py) · [Q](solutions/day06/question.txt))<br/><sub>Locates degree-2 corners and recovers exact `(r,c)` lattice coordinates from two BFS distance maps `d0, d1` to find the center (P1), then tests all 8 dihedral symmetries ($D_4$) against 3 anchors to locate node `2026` (P2).</sub> |

| Day 07 — Lava Flows | Day 08 — Word Pass |
| :---: | :---: |
| ![Day 7](assets/visualizations/day07.gif)<br/>**Constraint Propagation & Sparse Rational RREF** ([P1](solutions/day07/part1.py) · [P2](solutions/day07/part2.py) · [Q](solutions/day07/question.txt))<br/><sub>Propagates known anchors through offset and midpoint rules to solve `SHOVEL` (P1), then isolates the coupled unknown component and solves it exactly via sparse `Fraction` Gaussian elimination (RREF) for `X` (P2).</sub> | ![Day 8](assets/visualizations/day08.gif)<br/>**$O(\log N)$ Triangular-Index Fold-Back** ([P1](solutions/day08/part1.py) · [P2](solutions/day08/part2.py) · [Q](solutions/day08/question.txt))<br/><sub>Simulates reversed-chunk string growth directly (P1), then maps indices at $10^{14}$ backward in ~30 hops using `n = (isqrt(8x+1)+1)//2` until landing directly on the origin seed character (P2).</sub> |

| Day 09 — Peaceful Parlor | Day 10 — Icy Expanse |
| :---: | :---: |
| ![Day 9](assets/visualizations/day09.gif)<br/>**Degree-2 Propagation, DSU Subtour Blocking & Search** ([P1](solutions/day09/part1.py) · [P2](solutions/day09/part2.py) · [Q](solutions/day09/question.txt))<br/><sub>Forces pipe edges wherever a cell already has 2 open or 2 blocked sides (P1), then adds Union-Find (DSU) subtour elimination + backtracking to guarantee a single closed Hamiltonian loop (P2).</sub> | ![Day 10](assets/visualizations/day10.gif)<br/>**Shortest-Path BFS & Pairwise-Heuristic A*** ([P1](solutions/day10/part1.py) · [P2](solutions/day10/part2.py) · [Q](solutions/day10/question.txt))<br/><sub>Sums independent robot-to-shelter BFS distances (P1), then solves synchronized multi-robot broadcast control using A* guided by precomputed exact pairwise minimum broadcast distances (P2).</sub> |

| Day 11 — Sprawling Warehouse | Day 12 — Unfathomable Workshop |
| :---: | :---: |
| ![Day 11](assets/visualizations/day11.gif)<br/>**Forward Execution & Reverse Interval Preimage** ([P1](solutions/day11/part1.py) · [P2](solutions/day11/part2.py) · [Q](solutions/day11/question.txt))<br/><sub>Runs the conditional affine program forward from `acc = 2026` (P1), then works backward from `[2026, 2026]` by shifting, reflecting, splitting, and merging disjoint intervals to count all $1.28 \times 10^{14}$ valid inputs (P2).</sub> | ![Day 12](assets/visualizations/day12.gif)<br/>**Recursive Fractal Room Portal Dijkstra DP** ([P1](solutions/day12/part1.py) · [P2](solutions/day12/part2.py) · [Q](solutions/day12/question.txt))<br/><sub>Computes 4-portal (`T,R,B,L`) shortest distances on mundane rooms via BFS, then builds each recursion level bottom-up using Dijkstra over the $k \times k$ sub-room portal graph up to expansion level 8.</sub> |

---

## How the Automation Works

Every night at **12:00 AM EST (`America/Toronto`)** from December 1 through December 12, a scheduled background automation (`CRON_TZ=America/Toronto 0 0 1-12 12 *`) spawns a fresh autonomous agent conversation in this workspace and runs an 8-step pipeline:

```text
12:00 AM EST Cron Trigger
        │
        ▼
1. Fetch Puzzle & Input ──► python aoc_client.py input <day> & puzzle <day> 1
        │                   (settle guard waits until 00:00:03–00:00:05 EST + polite GET retries)
        ▼
2. Solve & Verify Part 1 ─► Parse examples from prompt → write solutions/dayXX/part1.py
        │                   with assert tests → iterate until all assertions pass
        ▼
3. Submit Part 1 ─────────► python aoc_client.py submit <day> 1 <answer>
        │                   (single POST, handles "too high"/"too low" & cooldowns, max 3 tries)
        ▼
4. Unlock & Solve Part 2 ─► python aoc_client.py puzzle <day> 2 (verifies 2 <article> parts)
        │                   → write solutions/dayXX/part2.py with assert tests & <30s runtime
        ▼
5. Submit Part 2 ─────────► python aoc_client.py submit <day> 2 <answer>
        │
        ▼
6. Log Run Summary ───────► Append answers, status, and attempt counts to run_log.md
        │
        ▼
7. Generate Algorithm GIF ─► Render day's algorithm visualization against real input into
        │                   assets/visualizations/dayXX.gif (Pillow + ffmpeg palettegen)
        ▼
8. Gated Git Push ────────► ONLY if both Part 1 & Part 2 are confirmed accepted:
                            save solutions/dayXX/question.txt, commit, and push to origin/main
```

### Automations Dashboard & Run History

![Automations Dashboard](assets/automations_dashboard.jpg)

See [`automation_prompt.md`](automation_prompt.md) for the exact system prompt executed on every scheduled midnight run, and [`run_log.md`](run_log.md) for the full 12-day run history (24/24 stars, 1st-attempt acceptance across every day).

---

## Guardrails & Respecting Advent of Code

To be a good citizen toward Advent of Code's servers and avoid wasted or broken submissions, the agent enforces strict rules on every run:

- **Midnight Settle Guard (`00:00:03`–`00:00:05` EST):** If `aoc_client.py` is invoked right at `00:00:00` (or up to 90s early due to clock skew), it sleeps locally until `00:00:03`–`00:00:05` EST before sending the first HTTP packet—avoiding pre-unlock `404`s.
- **`GET`-Only Polite Exponential Backoff:** `input` and `puzzle` (`GET`) retry up to **7 attempts** with exponential backoff capped at `30s` (`~3s → 6s → 12s → 24s → 30s`, ~2 min max) and validate response bodies + `min_parts` via atomic writes so transient `5xx` spikes or partial pages never corrupt `cache/`. `submit` (`POST`) is **never** auto-retried so a network timeout cannot double-submit and trigger AoC's rate-limit cooldown.
- **CLI-Only, Cached Fetching:** Never opens a browser to `adventofcode.com`. `aoc_client.py` sends a custom `User-Agent` header and caches puzzle inputs in `cache/dayXX_input.txt` so inputs are downloaded at most once.
- **Example Assertions Required Before Submission:** Neither Part 1 nor Part 2 is ever submitted until `part1.py` / `part2.py` passes `assert` checks against **every** example test case extracted from the puzzle description.
- **Capped Retries & Cooldown Compliance:** Maximum of **3 submission attempts** per part. If Advent of Code returns a rate-limit cooldown (`"You have Xm Ys left to wait"`), the agent waits the exact duration plus a 5-second buffer before retrying.
- **30-Second Runtime Budget:** Solutions must finish in under 30 seconds on the full puzzle input; if a brute-force approach is too slow (especially on Part 2), the agent optimizes the algorithm before submitting.
- **Gated Commits:** If either part fails verification or isn't accepted, the automation logs the status to `run_log.md` and **skips** `git commit` and `git push`.
- **Scoped Unattended Permissions & Secret Protection:**
  - `.env` (containing `AOC_SESSION`) and `.venv/` are gitignored so session cookies never leave the machine.
  - The unattended agent runs with explicit allowlisted permissions scoped strictly to this repository directory, the project's `.venv/bin/python` interpreter, `aoc_client.py`, and `git` (`status`, `add`, `commit`, `push`).

---

## Repository Structure

```text
adventOfCode2026/
├── aoc_client.py             # CLI client for fetching puzzles/inputs & submitting answers
├── automation_prompt.md      # Exact prompt executed by the midnight Antigravity automation
├── run_log.md                # Nightly log of Part 1 & Part 2 answers, status, and attempts used
├── assets/
│   ├── automations_dashboard.jpg
│   └── visualizations/
│       └── day01.gif .. day12.gif  # Algorithm visualization GIFs for all 12 days
├── visualizations/           # Python scripts to regenerate all 12 GIFs
├── cache/
│   ├── dayXX_input.txt       # Cached puzzle input per day
│   └── dayXX_puzzle.txt      # Cached raw Part 1 + Part 2 puzzle text
└── solutions/
    └── dayXX/
        ├── question.txt      # Full Part 1 + Part 2 problem statement
        ├── part1.py          # Part 1 solver + example assertions
        └── part2.py          # Part 2 solver + example assertions
```

---

## Running Locally

### 1. Environment Setup

Create a virtual environment, install dependencies (`requests` and `beautifulsoup4`), and add a `.env` file in the repo root:

```bash
python3 -m venv .venv
.venv/bin/pip install requests beautifulsoup4
```

```ini
# .env (gitignored — never committed)
AOC_SESSION=your_advent_of_code_session_cookie
AOC_USER_AGENT=https://github.com/shaf-m
```

### 2. Using `aoc_client.py`

```bash
# Download and cache input & puzzle text for a day
.venv/bin/python aoc_client.py input 3
.venv/bin/python aoc_client.py puzzle 3

# Submit an answer (level 1 or 2)
.venv/bin/python aoc_client.py submit 3 1 <answer>
```

### 3. Running Any Day's Solutions

Each solution file runs its built-in example `assert` suite first and then prints the answer for `cache/dayXX_input.txt`:

```bash
.venv/bin/python solutions/day01/part1.py
.venv/bin/python solutions/day01/part2.py
```
