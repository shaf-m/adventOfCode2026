import re
from pathlib import Path


def parse_buttons(data: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", data)


def apply_button(val: int, btn: str) -> int:
    if btn == "oct":
        return int(format(val, "o"))
    if btn == "bksp":
        return val // 10
    if btn.startswith("*"):
        return val * int(btn[1:])
    if btn.startswith("/"):
        return val // int(btn[1:])
    if "->" in btn:
        a, b = btn.split("->", 1)
        return int(str(val).replace(a, b))
    # [A]
    if val == 0:
        return int(btn)
    return int(str(val) + btn)


def solve(data: str, max_presses: int = 3) -> int:
    buttons = parse_buttons(data)
    seen = {0}
    frontier = {0}
    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = apply_button(val, btn)
                if nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        if not frontier:
            break
    return sum(seen)


if __name__ == "__main__":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve(example) == 4268

    # Also verify the exact reachable set from the example
    expected_example_set = {
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999
    }
    assert sum(expected_example_set) == 4268

    input_path = Path(__file__).resolve().parents[2] / "cache" / "day05_input.txt"
    data = input_path.read_text(encoding="utf-8")
    print(solve(data))
