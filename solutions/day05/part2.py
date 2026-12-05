import re
from collections import deque
from pathlib import Path


def parse_buttons(data: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", data)


def apply_button(val: int, btn: str) -> int:
    if btn == "oct":
        nxt = int(format(val, "o"))
    elif btn == "bksp":
        nxt = val // 10
    elif btn.startswith("*"):
        nxt = val * int(btn[1:])
    elif btn.startswith("/"):
        nxt = val // int(btn[1:])
    elif "->" in btn:
        a, b = btn.split("->", 1)
        nxt = int(str(val).replace(a, b))
    else:
        nxt = int(btn) if val == 0 else int(str(val) + btn)

    if nxt > 9999:
        return val
    return nxt


def solve(data: str) -> int:
    buttons = parse_buttons(data)
    seen = {0}
    queue = deque([0])
    while queue:
        val = queue.popleft()
        for btn in buttons:
            nxt = apply_button(val, btn)
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return sum(seen)


if __name__ == "__main__":
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert solve(example) == 35332647

    input_path = Path(__file__).resolve().parents[2] / "cache" / "day05_input.txt"
    data = input_path.read_text(encoding="utf-8")
    print(solve(data))
