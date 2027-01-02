"""Price all seven-run representations for the 144-edge hard orbit.

This is a bounded 3+1+3 meet-in-the-middle over edge trits. Full board
histograms come from the independently audited priced-corner calculation.
"""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from priced_corner_gate import BOARDS, POP, board_prices, frames, group_actions, moves, mul

CAP = 50


def edge(p):
    return bytes(i - 24 for i in p[24:36])


def inv(p):
    return bytes(p.index(i) for i in range(len(p)))


def image(x, p, c):
    return bytes(c[24 + x[p[i] - 24]] - 24 for i in range(24, 36))


def main():
    assert __debug__
    summary = json.loads((HERE / 'summary.json').read_text())
    row = next(r for r in summary['six_run_hard_orbits'] if r['orbit_size'] == 144)
    rep = bytes.fromhex(row['edge'])
    turn_index = {m: i for i, m in enumerate(moves)}
    sym = []
    for p, c in group_actions():
        rename = [turn_index[mul(inv(p), mul(m, p))] for m in moves]
        assert {rename[f] % 8 for f in BOARDS[0]} in map(set, BOARDS)
        goal_map = [frames.index(bytes(c[f[p[i]]] for i in range(60))) for f in frames]
        sym.append((p, c, goal_map))
    edges = {image(rep, p, c) for p, c, _ in sym}
    assert len(edges) == 144
    remaining = {(g, x) for g in range(12) for x in edges}
    pair_orbits = []
    while remaining:
        g, x = min(remaining)
        orbit = {(gm[g], image(x, p, c)) for p, c, gm in sym}
        assert orbit <= remaining
        remaining -= orbit
        pair_orbits.append((g, x, len(orbit)))
    assert len(pair_orbits) == 5 and sum(n for _, _, n in pair_orbits) == 12 * 144
    hist = [board_prices(b)[0] for b in BOARDS]
    lines = [' '.join(map(str, edge(m))) for m in moves]
    lines += [' '.join(map(str, h)) for board in hist for h in board]
    lines += [str(len(pair_orbits))]
    for g, x, _ in pair_orbits:
        delta = mul(inv(edge(frames[g])), x)
        lines.append(' '.join(map(str, delta)))
    text = '\n'.join(lines) + '\n'
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'seven'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'seven_price.cpp'),
                        '-o', str(exe)], check=True, timeout=CAP)
        result = subprocess.run([str(exe)], input=text, text=True, capture_output=True,
                                check=True, timeout=CAP).stdout
    counts = [json.loads(line) for line in result.splitlines()]
    assert len(counts) == len(pair_orbits)
    rows, sums = [], {21: 0, 23: 0}
    for (g, x, size), r in zip(pair_orbits, counts):
        assert 0 < r['paths'] < 1000000000
        for b in sums:
            sums[b] += size * int(r['at' + str(b)])
        rows.append(dict(goal=g, edge=x.hex(), pair_orbit_size=size, trit_paths=r['paths'],
                         endpoint_tuple_counts={b: r['at' + str(b)] for b in sums}))
    assert all(n % len(edges) == 0 for n in sums.values())
    per_edge = {b: n // len(edges) for b, n in sums.items()}
    outside = {b: max(0, POP - n) for b, n in per_edge.items()}
    print(json.dumps(dict(
        scope='Full-state endpoint tuple bound for at most seven runs, on the 144-edge orbit only.',
        edge_representative=rep.hex(), edge_orbit_size=len(edges), legal_states_per_edge=str(POP),
        pair_orbits=rows, endpoint_tuple_upper_per_edge={b: str(n) for b, n in per_edge.items()},
        outside_route_lower_per_edge={b: str(n) for b, n in outside.items()},
        outside_route_lower_entire_orbit={b: str(n * len(edges)) for b, n in outside.items()}),
        indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
