#!/usr/bin/env python3
"""Advent of Code 2026 - Day 1, Part 1."""
from collections import Counter
from math import prod
from pathlib import Path

EXAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def solve(data: str) -> int:
    ids = [int(line.strip()) for line in data.splitlines() if line.strip()]
    top_three = [id_num for id_num, _ in Counter(ids).most_common(3)]
    return prod(top_three)


def test_examples() -> None:
    assert solve(EXAMPLE) == 186276


if __name__ == "__main__":
    test_examples()
    print("All Part 1 example assertions passed!")
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day01_input.txt"
    answer = solve(input_path.read_text())
    print(f"Part 1 Answer: {answer}")
