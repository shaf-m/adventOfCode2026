import re
from pathlib import Path


def parse_instructions(data: str):
    instructions = []
    pattern = re.compile(
        r"^acc = (acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
    )
    for line in data.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = pattern.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line}")
        if m.group(2) is not None:
            op = ("add", int(m.group(2)))
        else:
            op = ("sub", int(m.group(3)))
        cond = None
        if m.group(4) is not None:
            cond = (m.group(4), int(m.group(5)))
        instructions.append((op, cond))
    return instructions


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for l, r in intervals[1:]:
        prev_l, prev_r = merged[-1]
        if l <= prev_r + 1:
            if r > prev_r:
                merged[-1] = (prev_l, r)
        else:
            merged.append((l, r))
    return merged


def preimage_intervals(instructions, target_acc: int = 2026):
    intervals = [(target_acc, target_acc)]
    for (op_type, val), cond in reversed(instructions):
        next_intervals = []
        if cond is None:
            if op_type == "add":
                for l, r in intervals:
                    next_intervals.append((l - val, r - val))
            else:
                for l, r in intervals:
                    next_intervals.append((val - r, val - l))
        else:
            cmp_op, thresh = cond
            if cmp_op == "<":
                # False branch: x >= thresh and x in [l, r]
                for l, r in intervals:
                    nl = max(l, thresh)
                    if nl <= r:
                        next_intervals.append((nl, r))
                # True branch: x <= thresh - 1
                hi = thresh - 1
                if op_type == "add":
                    for l, r in intervals:
                        nl = l - val
                        nr = min(r - val, hi)
                        if nl <= nr:
                            next_intervals.append((nl, nr))
                else:
                    for l, r in intervals:
                        nl = val - r
                        nr = min(val - l, hi)
                        if nl <= nr:
                            next_intervals.append((nl, nr))
            else:  # cmp_op == ">"
                # False branch: x <= thresh and x in [l, r]
                for l, r in intervals:
                    nr = min(r, thresh)
                    if l <= nr:
                        next_intervals.append((l, nr))
                # True branch: x >= thresh + 1
                lo = thresh + 1
                if op_type == "add":
                    for l, r in intervals:
                        nl = max(l - val, lo)
                        nr = r - val
                        if nl <= nr:
                            next_intervals.append((nl, nr))
                else:
                    for l, r in intervals:
                        nl = max(val - r, lo)
                        nr = val - l
                        if nl <= nr:
                            next_intervals.append((nl, nr))
        intervals = merge_intervals(next_intervals)
    return intervals


def solve(data: str, target_acc: int = 2026) -> int:
    instructions = parse_instructions(data)
    intervals = preimage_intervals(instructions, target_acc)
    return sum(r - l + 1 for l, r in intervals)


EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

EXAMPLE_EXPECTED = {
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
}

_ex_intervals = preimage_intervals(parse_instructions(EXAMPLE), 2026)
_ex_values = {x for l, r in _ex_intervals for x in range(l, r + 1)}
assert _ex_values == EXAMPLE_EXPECTED
assert solve(EXAMPLE, 2026) == 40


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day11_input.txt"
    data = input_path.read_text()
    print(solve(data))
