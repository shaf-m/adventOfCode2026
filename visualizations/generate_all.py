#!/usr/bin/env python3
"""Generate all 12 Advent of Code 2026 algorithm visualization GIFs."""
from viz_days_01_04 import make_day01, make_day02, make_day03, make_day04
from viz_days_05_08 import make_day05, make_day06, make_day07, make_day08
from viz_days_09_12 import make_day09, make_day10, make_day11, make_day12


def main() -> None:
    for fn in (
        make_day01,
        make_day02,
        make_day03,
        make_day04,
        make_day05,
        make_day06,
        make_day07,
        make_day08,
        make_day09,
        make_day10,
        make_day11,
        make_day12,
    ):
        fn()


if __name__ == "__main__":
    main()
