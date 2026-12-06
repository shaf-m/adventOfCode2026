from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from part1 import parse_graph, reconstruct_grid


D4_TRANSFORMS = [
    lambda r, c: (r, c),
    lambda r, c: (r, -c),
    lambda r, c: (-r, c),
    lambda r, c: (-r, -c),
    lambda r, c: (c, r),
    lambda r, c: (c, -r),
    lambda r, c: (-c, r),
    lambda r, c: (-c, -r),
]


def solve(
    data: str,
    anchors: dict[int, tuple[int, int]] | None = None,
    query_id: int = 2026,
) -> str:
    if anchors is None:
        anchors = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }

    adj = parse_graph(data)
    _, grid = reconstruct_grid(adj)
    pos = {node_id: coord for coord, node_id in grid.items()}

    matches = []
    for transform in D4_TRANSFORMS:
        r1, c1 = pos[1]
        tx1, ty1 = transform(r1, c1)
        dx = anchors[1][0] - tx1
        dy = anchors[1][1] - ty1

        if all(
            (transform(*pos[nid])[0] + dx, transform(*pos[nid])[1] + dy) == target
            for nid, target in anchors.items()
        ):
            qx, qy = transform(*pos[query_id])
            matches.append(f"{qx + dx},{qy + dy}")

    assert len(matches) == 1, f"Expected unique orientation match, got {matches}"
    return matches[0]


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


if __name__ == "__main__":
    assert (
        solve(
            EXAMPLE,
            anchors={1: (11, 20), 2: (10, 22), 3: (12, 20)},
            query_id=7,
        )
        == "12,22"
    )
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day06_input.txt"
    answer = solve(input_path.read_text())
    print(f"Part 2: {answer}")
