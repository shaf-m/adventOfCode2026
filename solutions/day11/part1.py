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


def run_program(instructions, start_acc: int = 2026) -> int:
    acc = start_acc
    for (op_type, val), cond in instructions:
        if cond is not None:
            cmp_op, threshold = cond
            if cmp_op == "<" and not (acc < threshold):
                continue
            if cmp_op == ">" and not (acc > threshold):
                continue
        if op_type == "add":
            acc = acc + val
        else:
            acc = val - acc
    return acc


def solve(data: str, start_acc: int = 2026) -> int:
    instructions = parse_instructions(data)
    return run_program(instructions, start_acc)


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

assert solve(EXAMPLE, 2026) == 3545


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day11_input.txt"
    data = input_path.read_text()
    print(solve(data))
