#!/usr/bin/env python3
"""Advent of Code 2026 - Day 2, Part 2."""
from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def solve(data: str) -> int:
    program = data.strip()
    counts = [0] * 6
    for ch in program:
        counts[COLOR_IDX[ch]] += 1

    curr = COLOR_IDX["r"]
    total_distance = 0
    remaining = len(program)

    while remaining > 0:
        best_color = -1
        best_dist = -1
        for c in range(6):
            if counts[c] > 0:
                dist = (c - curr - 1) % 6 + 1
                if dist > best_dist:
                    best_dist = dist
                    best_color = c
        # Use all remaining instances of best_color: first gives best_dist, rest give 6 each
        k = counts[best_color]
        total_distance += best_dist + 6 * (k - 1)
        counts[best_color] = 0
        remaining -= k
        curr = best_color

    return total_distance


def test_examples():
    assert solve("rybryb") == 32
    assert solve("vrvbvg") == 33
    assert solve("groovyyoyo") == 55
    assert solve("roygbvroygbvroygbv") == 103


if __name__ == "__main__":
    test_examples()
    print("All Part 2 example assertions passed!")
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day02_input.txt"
    answer = solve(input_path.read_text())
    print(f"Part 2 Answer: {answer}")
