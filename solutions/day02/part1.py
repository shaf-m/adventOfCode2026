#!/usr/bin/env python3
"""Advent of Code 2026 - Day 2, Part 1."""
from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def solve(data: str) -> int:
    program = data.strip()
    curr = COLOR_IDX["r"]
    total_distance = 0
    for ch in program:
        target = COLOR_IDX[ch]
        dist = (target - curr - 1) % 6 + 1
        total_distance += dist
        curr = target
    return total_distance


def test_examples():
    assert solve("obbvb") == 16
    assert solve("roygbv") == 11
    assert solve("vbgyor") == 30
    assert solve("vvvvvv") == 35


if __name__ == "__main__":
    test_examples()
    print("All Part 1 example assertions passed!")
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day02_input.txt"
    answer = solve(input_path.read_text())
    print(f"Part 1 Answer: {answer}")
