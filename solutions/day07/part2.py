import re
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

COUPLED_EXAMPLE = """\
A is at 10,20
MA is between A and X
MB is between MA and X
MB is +15,-30 from A
"""


def _parse_equations(
    data: str,
) -> tuple[dict[str, tuple[int, int]], list[tuple[dict[str, int], int, int]]]:
    known: dict[str, tuple[int, int]] = {}
    eqs: list[tuple[dict[str, int], int, int]] = []
    for line in data.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            known[m.group(1)] = (int(m.group(2)), int(m.group(3)))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            b, dx, dy, a = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            eqs.append(({b: 1, a: -1}, dx, dy))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            z, a, b = m.group(1), m.group(2), m.group(3)
            coeffs: dict[str, int] = defaultdict(int)
            coeffs[z] += 2
            coeffs[a] -= 1
            coeffs[b] -= 1
            eqs.append((dict(coeffs), 0, 0))
        else:
            raise ValueError(f"Unrecognized line: {line}")
    return known, eqs


def solve(data: str, target: str = "X") -> str:
    """Solve Day 7 Part 2: find the coordinates of target (default 'X') via linear system RREF."""
    known, eqs = _parse_equations(data)
    if target in known:
        tx, ty = known[target]
        return f"{tx},{ty}"

    # Eliminate known variables and propagate 1-unknown equations iteratively
    reduced_eqs: list[tuple[dict[str, Fraction], Fraction, Fraction]] = []
    for coeffs, rx, ry in eqs:
        c_frac = {v: Fraction(c) for v, c in coeffs.items() if c != 0}
        reduced_eqs.append((c_frac, Fraction(rx), Fraction(ry)))

    changed = True
    while changed:
        changed = False
        new_eqs: list[tuple[dict[str, Fraction], Fraction, Fraction]] = []
        for coeffs, rx, ry in reduced_eqs:
            rem: dict[str, Fraction] = {}
            for v, c in coeffs.items():
                if v in known:
                    kx, ky = known[v]
                    rx -= c * kx
                    ry -= c * ky
                else:
                    rem[v] = c
            if len(rem) == 1:
                v, c = next(iter(rem.items()))
                vx, vy = rx / c, ry / c
                assert vx.denominator == 1 and vy.denominator == 1
                known[v] = (int(vx), int(vy))
                changed = True
            elif rem:
                new_eqs.append((rem, rx, ry))
            else:
                assert rx == 0 and ry == 0, f"Inconsistent system: {rx}, {ry}"
        reduced_eqs = new_eqs
        if target in known:
            tx, ty = known[target]
            return f"{tx},{ty}"

    # Restrict to the connected component containing target
    adj: dict[str, set[str]] = defaultdict(set)
    for coeffs, _, _ in reduced_eqs:
        vs = list(coeffs)
        for u in vs:
            adj[u].update(vs)

    comp = {target}
    stack = [target]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in comp:
                comp.add(v)
                stack.append(v)

    comp_eqs = [(c, rx, ry) for c, rx, ry in reduced_eqs if any(v in comp for v in c)]
    vars_list = sorted(comp)
    idx = {v: i for i, v in enumerate(vars_list)}
    n = len(vars_list)

    # Sparse-friendly RREF using dicts per row
    rows: list[tuple[dict[int, Fraction], Fraction, Fraction]] = []
    for coeffs, rx, ry in comp_eqs:
        rows.append(({idx[v]: c for v, c in coeffs.items()}, rx, ry))

    pivots: dict[int, int] = {}
    r = 0
    for c in range(n):
        piv = next((rr for rr in range(r, len(rows)) if c in rows[rr][0]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        prow, prx, pry = rows[r]
        div = prow[c]
        if div != 1:
            prow = {j: val / div for j, val in prow.items()}
            prx /= div
            pry /= div
            rows[r] = (prow, prx, pry)
        for rr in range(len(rows)):
            if rr == r or c not in rows[rr][0]:
                continue
            rrow, rrx, rry = rows[rr]
            fac = rrow[c]
            for j, val in prow.items():
                nv = rrow.get(j, Fraction(0)) - fac * val
                if nv:
                    rrow[j] = nv
                else:
                    rrow.pop(j, None)
            rrx -= fac * prx
            rry -= fac * pry
            rows[rr] = (rrow, rrx, rry)
        pivots[c] = r
        r += 1

    xi = idx[target]
    assert xi in pivots, f"{target} is not uniquely determined"
    trow, trx, try_ = rows[pivots[xi]]
    assert list(trow.keys()) == [xi], f"{target} depends on free variables: {trow}"
    assert trx.denominator == 1 and try_.denominator == 1
    return f"{int(trx)},{int(try_)}"


if __name__ == "__main__":
    assert solve(EXAMPLE, target="SHOVEL") == "10185,13797"
    # M1 = (A + X)/2, M2 = (M1 + X)/2 = A/4 + 3X/4 = A + (15,-30) => 3(X-A)/4 = (15,-30) => X = A + (20,-40) = (30,-20)
    assert solve(COUPLED_EXAMPLE, target="X") == "30,-20"
    input_path = Path(__file__).resolve().parents[2] / "cache" / "day07_input.txt"
    print(solve(input_path.read_text()))
