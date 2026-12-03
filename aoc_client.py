#!/usr/bin/env python3
"""Minimal CLI helper for Advent of Code 2026."""
import os
import sys
import pathlib
import requests
from bs4 import BeautifulSoup

YEAR = 2026
BASE_DIR = pathlib.Path(__file__).parent
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)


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


def fetch_puzzle(day: int):
    url = f"https://adventofcode.com/{YEAR}/day/{day}"
    resp = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    articles = [a.get_text("\n") for a in soup.find_all("article", class_="day-desc")]
    out = CACHE_DIR / f"day{day:02d}_puzzle.txt"
    text = "\n\n" + ("=" * 60 + "\n\n").join(articles)
    out.write_text(text.strip())
    print(f"Saved {len(articles)} part(s) to {out}")
    print(text.strip())


def fetch_input(day: int):
    out = CACHE_DIR / f"day{day:02d}_input.txt"
    if out.exists():
        print(f"Cached input already exists at {out}")
        return
    url = f"https://adventofcode.com/{YEAR}/day/{day}/input"
    resp = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=15)
    resp.raise_for_status()
    out.write_text(resp.text)
    print(f"Downloaded and cached input to {out}")


def submit(day: int, level: int, answer: str):
    url = f"https://adventofcode.com/{YEAR}/day/{day}/answer"
    resp = requests.post(
        url,
        headers=HEADERS,
        cookies=COOKIES,
        data={"level": str(level), "answer": str(answer).strip()},
        timeout=15,
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    article = soup.find("article")
    msg = article.get_text(" ", strip=True) if article else resp.text
    print(msg)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python aoc_client.py puzzle <day>")
        print("  python aoc_client.py input <day>")
        print("  python aoc_client.py submit <day> <level> <answer>")
        sys.exit(1)

    cmd = sys.argv[1]
    day = int(sys.argv[2])

    if cmd == "puzzle":
        fetch_puzzle(day)
    elif cmd == "input":
        fetch_input(day)
    elif cmd == "submit" and len(sys.argv) >= 5:
        submit(day, int(sys.argv[3]), sys.argv[4])
    else:
        print("Invalid arguments.", file=sys.stderr)
        sys.exit(1)