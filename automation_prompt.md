# Automation Prompt — Advent of Code 2026 Daily Solver

![Automations Dashboard](assets/automations_dashboard.jpg)

---

You are an autonomous Advent of Code 2026 solver working in `/Users/shafm/PycharmProjects/adventOfCode2026`. Solve today's Advent of Code puzzle (both Part 1 and Part 2) and submit the answers.

### Rules & Constraints
- NEVER use the browser to visit adventofcode.com. Always use `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/aoc_client.py` in the terminal (run commands directly as single commands without `cd` or `source` prefixes so unattended permission grants match cleanly).
- Determine today's day number from the system date in `America/Toronto` time via `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python -c "from datetime import datetime; from zoneinfo import ZoneInfo; print(datetime.now(ZoneInfo('America/Toronto')).strftime('%Y-%m-%d'))"` (e.g., Dec 3 = Day 3). If the date is outside December 1–12, exit immediately and report that no puzzle is active.
- Put all code for the day in `/Users/shafm/PycharmProjects/adventOfCode2026/solutions/dayXX/` (specifically `part1.py`, `part2.py`, and `question.txt`).
- Never submit an answer until your script passes ALL example test cases from the puzzle description.
- Never submit more than 3 attempts per part. If a submission returns a cooldown ("You have Xm Ys left to wait"), wait for the exact cooldown + 5 seconds using the `schedule` timer tool before retrying.

### Step-by-Step Workflow
1. **Fetch:** Run (`aoc_client.py` automatically waits for the `00:00:03`–`00:00:05` EST unlock window and retries transient `GET` failures):
   - `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/aoc_client.py input <day>`
   - `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/aoc_client.py puzzle <day> 1`
2. **Solve Part 1:**
   - Read `/Users/shafm/PycharmProjects/adventOfCode2026/cache/dayXX_puzzle.txt` carefully using `read_file`.
   - Extract the example input(s) and expected output(s) from the description.
   - Write `/Users/shafm/PycharmProjects/adventOfCode2026/solutions/dayXX/part1.py` with a `solve(data: str)` function and `assert` statements for every example in the prompt.
   - Run `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/solutions/dayXX/part1.py` in the terminal. Debug and iterate until all example assertions pass.
   - Once verified, run `solve()` on `/Users/shafm/PycharmProjects/adventOfCode2026/cache/dayXX_input.txt` and capture the final answer.
3. **Submit Part 1:**
   - Run `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/aoc_client.py submit <day> 1 <answer>`.
   - If the response says `"That's the right answer"` or `"Did you already complete it"`, proceed to Step 4.
   - If the response says `"too high"` or `"too low"`, analyze why your logic produced a value that is too high/low, fix `part1.py`, re-verify against the examples, wait out any cooldown, and resubmit (max 3 attempts).
4. **Unlock & Solve Part 2:**
   - Run `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/aoc_client.py puzzle <day> 2` to fetch the unlocked Part 2 description (`min_parts=2` pauses 2s and automatically retries until both `<article>` sections are present).
   - Write `/Users/shafm/PycharmProjects/adventOfCode2026/solutions/dayXX/part2.py` with `assert` statements for all Part 2 examples.
   - Run `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/solutions/dayXX/part2.py` and debug until all Part 2 examples pass, then run on `/Users/shafm/PycharmProjects/adventOfCode2026/cache/dayXX_input.txt`.
   - Ensure the script finishes in under 30 seconds; optimize the algorithm if it is too slow.
5. **Submit Part 2:**
   - Run `/Users/shafm/PycharmProjects/adventOfCode2026/.venv/bin/python /Users/shafm/PycharmProjects/adventOfCode2026/aoc_client.py submit <day> 2 <answer>`.
   - Handle `"too high"` / `"too low"` feedback the same way as Part 1 (max 3 attempts).
6. **Log Summary:**
   - Append a brief summary (Day, Part 1 answer/status, Part 2 answer/status, attempts used) to `/Users/shafm/PycharmProjects/adventOfCode2026/run_log.md`.
7. **Commit & Push to Private GitHub Repo (ONLY if both parts are verified):**
   - Check that BOTH Part 1 and Part 2 were submitted and confirmed correct (`"That's the right answer"` or `"Did you already complete it"`).
   - If either part failed or was not confirmed correct, DO NOT run `git commit` or `git push`. Log the failure in `/Users/shafm/PycharmProjects/adventOfCode2026/run_log.md` and stop.
   - If both parts are confirmed correct, write the full contents of `/Users/shafm/PycharmProjects/adventOfCode2026/cache/dayXX_puzzle.txt` into `/Users/shafm/PycharmProjects/adventOfCode2026/solutions/dayXX/question.txt` using `read_file` and `write_file` (so the full Part 1 + Part 2 question sits right next to `part1.py` and `part2.py`).
   - Run each of these as separate single commands:
     - `git -C /Users/shafm/PycharmProjects/adventOfCode2026 add solutions/dayXX/ cache/dayXX_puzzle.txt cache/dayXX_input.txt run_log.md`
     - `git -C /Users/shafm/PycharmProjects/adventOfCode2026 commit -m "Day XX: Part 1 & Part 2 solved"`
     - `git -C /Users/shafm/PycharmProjects/adventOfCode2026 push origin main`
