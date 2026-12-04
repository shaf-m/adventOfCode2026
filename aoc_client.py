#!/usr/bin/env python3
"""CLI helper for Advent of Code 2026 with midnight settle guard and polite GET retries."""
from datetime import datetime, timedelta
import os
import pathlib
import random
import sys
import time
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

YEAR = 2026
AOC_TZ = ZoneInfo("America/Toronto")
BASE_DIR = pathlib.Path(__file__).parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

RETRYABLE_STATUS_CODES = {404, 429, 500, 502, 503, 504}
INVALID_INPUT_PREFIXES = (
    "please don't repeatedly request",
    "puzzle inputs differ by user",
    "404 not found",
    "500 internal server error",
)


def load_env():
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()
SESSION = os.environ.get("AOC_SESSION")
USER_AGENT = os.environ.get("AOC_USER_AGENT", "https://github.com/shaf-m")

if not SESSION:
    print("ERROR: AOC_SESSION not set in .env or environment.", file=sys.stderr)
    sys.exit(1)

HEADERS = {"User-Agent": USER_AGENT}
COOKIES = {"session": SESSION}


def wait_for_unlock(day: int, max_early_wait_seconds: float = 90.0):
    """Ensure we never send a request before 00:00:03–00:00:05 EST on unlock night."""
    unlock_base = datetime(YEAR, 12, day, 0, 0, 3, tzinfo=AOC_TZ)
    target = unlock_base + timedelta(seconds=random.uniform(0.0, 2.0))
    now = datetime.now(AOC_TZ)
    remaining = (target - now).total_seconds()
    if remaining <= 0:
        return
    if remaining > max_early_wait_seconds:
        print(
            f"ERROR: Day {day} has not unlocked yet (unlocks {unlock_base.isoformat()}). "
            "Refusing to poll early.",
            file=sys.stderr,
        )
        sys.exit(1)
    print(
        f"Waiting {remaining:.2f}s until {target.strftime('%H:%M:%S.%f')[:-3]} EST settle window...",
        file=sys.stderr,
    )
    time.sleep(remaining)


def _backoff_seconds(attempt: int, base_delay: float = 3.0, max_delay: float = 30.0, resp=None) -> float:
    delay = min(base_delay * (2 ** (attempt - 1)), max_delay) + random.uniform(0.0, 1.0)
    if resp is not None:
        retry_after = resp.headers.get("Retry-After")
        if retry_after:
            try:
                delay = max(delay, min(float(retry_after), 60.0))
            except ValueError:
                pass
    return delay


def _atomic_write(path: pathlib.Path, content: str):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content)
    tmp.replace(path)


def fetch_puzzle(day: int, min_parts: int = 1, max_attempts: int = 7):
    wait_for_unlock(day)
    if min_parts >= 2:
        # Polite brief pause right after Part 1 submission so Part 2 unlock propagates
        time.sleep(2.0)

    url = f"https://adventofcode.com/{YEAR}/day/{day}"
    last_err = None

    for attempt in range(1, max_attempts + 1):
        resp = None
        try:
            resp = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=15)
            if resp.status_code in RETRYABLE_STATUS_CODES:
                last_err = f"HTTP {resp.status_code}"
            else:
                resp.raise_for_status()
                soup = BeautifulSoup(resp.text, "html.parser")
                articles = [a.get_text("\n") for a in soup.find_all("article", class_="day-desc")]
                if len(articles) >= min_parts:
                    out = CACHE_DIR / f"day{day:02d}_puzzle.txt"
                    text = ("\n\n" + ("=" * 60 + "\n\n").join(articles)).strip()
                    _atomic_write(out, text)
                    print(f"Saved {len(articles)} part(s) to {out}")
                    print(text)
                    return
                last_err = f"found {len(articles)} part(s), expected >= {min_parts}"
        except requests.RequestException as exc:
            if resp is not None and resp.status_code not in RETRYABLE_STATUS_CODES:
                raise
            last_err = str(exc)

        if attempt < max_attempts:
            delay = _backoff_seconds(attempt, resp=resp)
            print(
                f"[puzzle day {day}] Attempt {attempt}/{max_attempts} incomplete ({last_err}); "
                f"retrying in {delay:.1f}s...",
                file=sys.stderr,
            )
            time.sleep(delay)

    print(
        f"ERROR: Failed to fetch Day {day} puzzle (min_parts={min_parts}) after {max_attempts} attempts: {last_err}",
        file=sys.stderr,
    )
    sys.exit(1)


def fetch_input(day: int, max_attempts: int = 7):
    out = CACHE_DIR / f"day{day:02d}_input.txt"
    if out.exists() and out.stat().st_size > 0:
        print(f"Cached input already exists at {out}")
        return

    wait_for_unlock(day)
    url = f"https://adventofcode.com/{YEAR}/day/{day}/input"
    last_err = None

    for attempt in range(1, max_attempts + 1):
        resp = None
        try:
            resp = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=15)
            if resp.status_code in RETRYABLE_STATUS_CODES:
                last_err = f"HTTP {resp.status_code}"
            else:
                resp.raise_for_status()
                body = resp.text
                stripped_lower = body.strip().lower()
                if not stripped_lower:
                    last_err = "empty response body"
                elif stripped_lower.startswith(INVALID_INPUT_PREFIXES):
                    last_err = f"unexpected response content: {body.strip()[:80]}"
                else:
                    _atomic_write(out, body)
                    print(f"Downloaded and cached input to {out}")
                    return
        except requests.RequestException as exc:
            if resp is not None and resp.status_code not in RETRYABLE_STATUS_CODES:
                raise
            last_err = str(exc)

        if attempt < max_attempts:
            delay = _backoff_seconds(attempt, resp=resp)
            print(
                f"[input day {day}] Attempt {attempt}/{max_attempts} failed ({last_err}); "
                f"retrying in {delay:.1f}s...",
                file=sys.stderr,
            )
            time.sleep(delay)

    print(
        f"ERROR: Failed to fetch Day {day} input after {max_attempts} attempts: {last_err}",
        file=sys.stderr,
    )
    sys.exit(1)


def submit(day: int, level: int, answer: str):
    """Single POST submission — intentionally NEVER auto-retried to avoid triggering AoC cooldowns."""
    url = f"https://adventofcode.com/{YEAR}/day/{day}/answer"
    resp = requests.post(
        url,
        headers=HEADERS,
        cookies=COOKIES,
        data={"level": str(level), "answer": str(answer).strip()},
        timeout=20,
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    article = soup.find("article")
    msg = article.get_text(" ", strip=True) if article else resp.text
    print(msg)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python aoc_client.py puzzle <day> [min_parts]")
        print("  python aoc_client.py input <day>")
        print("  python aoc_client.py submit <day> <level> <answer>")
        sys.exit(1)

    cmd = sys.argv[1]
    day = int(sys.argv[2])

    if cmd == "puzzle":
        min_parts = int(sys.argv[3]) if len(sys.argv) >= 4 else 1
        fetch_puzzle(day, min_parts=min_parts)
    elif cmd == "input":
        fetch_input(day)
    elif cmd == "submit" and len(sys.argv) >= 5:
        submit(day, int(sys.argv[3]), sys.argv[4])
    else:
        print("Invalid arguments.", file=sys.stderr)
        sys.exit(1)
