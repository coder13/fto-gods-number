"""Upper bound full states reachable on hard edges in <=6 runs and <=23 turns.

The bound counts priced board-action tuples, including all goal frames.
Collisions can only make the number of distinct states smaller.
"""
from collections import Counter
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, group_actions, identity, moves

BOARDS = ((0, 1, 2, 5), (3, 4, 6, 7))
CAP = 40
BUDGET = 23
POP = 11520 * 369600 ** 2


def mul(p, q):
    return q.translate(p + bytes(range(len(p), 256)))


def restrict(p, sites):
    return bytes(p[i] if i in sites else i for i in range(60))


def closure(gens, one):
    seen, queue = {one: 0}, [one]
    for p in queue:
        for g in gens:
            q = mul(p, g)
            if q not in seen:
                seen[q] = len(queue)
                queue.append(q)
    return queue, seen


def board_prices(board):
    # Full-site factorization gives an upper bound on the board group.
    # Corner action identifies its core and edge action identifies its trits.
    trit_sites = set(range(24, 36)) | {36 + 3*f + j for f in board for j in range(3)}
    core_sites = set(range(60)) - trit_sites
    gen = [moves[f] for f in board] + [moves[f + 8] for f in board]
    assert all({p[i] for i in trit_sites} == trit_sites and
               {p[i] for i in core_sites} == core_sites for p in gen)
    cg = [restrict(p, core_sites) for p in gen]
    tg = [restrict(p, trit_sites) for p in gen]
    core, ci = closure(cg, identity)
    trit, ti = closure(tg, identity)
    assert len(core) == 11520 and len(trit) == 81
    assert len({p[:24] for p in core}) == 11520
    assert len({p[24:36] for p in trit}) == 81
    assert all(mul(c, t) == p for c, t, p in zip(cg, tg, gen))
    assert all(p[24:36] == identity[24:36] for p in core)
    assert all(p[:24] == identity[:24] for p in trit)
    # The edge-trit coordinate is the base-3 exponent of each face.
    hperm = []
    for h in range(81):
        p, n = identity, h
        for f in board:
            t, n = n % 3, n // 3
            for _ in range(t):
                p = mul(p, moves[f])
        hperm.append(p[24:36])
    assert len(set(hperm)) == 81 and set(hperm) == {p[24:36] for p in trit}
    ct = [[ci[mul(p, g)] for g in cg] for p in core]
    ht = []
    for h in range(81):
        row = []
        for j in range(8):
            f, delta = j % 4, 1 if j < 4 else 2
            digit = (h // (3 ** f)) % 3
            row.append(h + (((digit + delta) % 3) - digit) * 3 ** f)
        ht.append(row)
    d = bytearray([255]) * (11520 * 81)
    d[0] = 0
    queue = [0]
    for k in queue:
        c, h = divmod(k, 81)
        for j in range(8):
            v = ct[c][j] * 81 + ht[h][j]
            if d[v] == 255:
                d[v] = d[k] + 1
                queue.append(v)
    assert len(queue) == 933120 and max(d) == 11
    hist = [Counter(d[c * 81 + h] for c in range(11520)) for h in range(81)]
    assert all(sum(x.values()) == 11520 for x in hist)
    return [[hist[h][i] for i in range(BUDGET + 1)] for h in range(81)], hperm


def conv(a, b):
    out = [0] * (BUDGET + 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b[:BUDGET + 1 - i]):
                if y:
                    out[i + j] += x * y
    return out


def main():
    assert __debug__
    summary = json.loads((HERE / 'summary.json').read_text())
    reps = [bytes.fromhex(r['edge']) for r in summary['six_run_hard_orbits']]
    sizes = [r['orbit_size'] for r in summary['six_run_hard_orbits']]
    assert len(reps) == 4 and sum(sizes) == 864
    edge = lambda p: bytes(i - 24 for i in p[24:36])
    em, goals = [edge(p) for p in moves], [edge(f) for f in frames]
    hard = {bytes.fromhex(line.split()[0]) for line in (HERE / 'hard.tsv').read_text().splitlines()}
    orbits = [set() for _ in reps]
    turns = {p: i for i, p in enumerate(moves)}
    for p, c in group_actions():
        pi = bytes(p.index(i) for i in range(60))
        rename = [turns[mul(pi, mul(m, p))] for m in moves]
        assert {rename[f] % 8 for f in BOARDS[0]} in map(set, BOARDS)
        assert all(bytes(c[f[p[i]]] for i in range(60)) in frames for f in frames)
        for orbit, x in zip(orbits, reps):
            orbit.add(bytes(c[24 + x[p[i] - 24]] - 24 for i in range(24, 36)))
    assert [len(o) for o in orbits] == sizes
    assert sum(map(len, orbits)) == len(set.union(*orbits)) == len(hard)
    assert set.union(*orbits) == hard
    priced = [board_prices(b) for b in BOARDS]
    hist = [p[0] for p in priced]
    # Compute the full edge action of each trit in the same digit order.
    def pmul(p, q):
        return bytes(p[i] for i in q)
    hs = []
    for board in BOARDS:
        row = []
        for h in range(81):
            p, n = bytes(range(12)), h
            for f in board:
                t, n = n % 3, n // 3
                for _ in range(t):
                    p = pmul(p, em[f])
            row.append(p)
        assert len(set(row)) == 81
        hs.append(row)
    assert all(set(p[24:36]) == set(range(24, 36)) for p in moves)
    text = ''.join(' '.join(map(str, p)) + '\n' for p in em + goals)
    text += str(len(reps)) + '\n' + ''.join(' '.join(map(str, p)) + '\n' for p in reps)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        exe, paths = tmp / 'paths', tmp / 'paths.bin'
        audit = tmp / 'full_board_audit'
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'full_board_audit.cpp'),
                        '-o', str(audit)], check=True, timeout=CAP)
        full_input = ''.join(' '.join(map(str, p)) + '\n' for p in moves)
        full_hist = json.loads(subprocess.run([str(audit)], input=full_input, text=True,
                                             capture_output=True, check=True, timeout=CAP).stdout)
        assert full_hist == hist
        subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'edge_paths.cpp'),
                        '-o', str(exe)], check=True, timeout=CAP)
        result = subprocess.run([str(exe), str(paths)], input=text, text=True,
                                capture_output=True, check=True, timeout=CAP)
        path_count = json.loads(result.stdout)['paths']
        raw = paths.read_bytes()
    assert len(raw) == 9 * path_count
    seen, path_hist = set(), Counter()
    counts = [[0] * (BUDGET + 1) for _ in reps]
    pair = {(a, b): conv(hist[0][a], hist[1][b]) for a in range(81) for b in range(81)}
    for off in range(0, len(raw), 9):
        row = raw[off:off + 9]
        assert row not in seen
        seen.add(row)
        target, goal, start, *trits = row
        assert target < 4 and goal < 12 and start < 2 and all(h < 81 for h in trits)
        p = goals[goal]
        for j, h in enumerate(trits):
            p = pmul(p, hs[start ^ (j % 2)][h])
        assert p == reps[target]
        path_hist[target] += 1
        polys = [pair[trits[j], trits[j + 1]] if start == 0
                 else pair[trits[j + 1], trits[j]] for j in (0, 2, 4)]
        v = conv(conv(polys[0], polys[1]), polys[2])
        for d, n in enumerate(v):
            counts[target][d] += n
    assert len(seen) == path_count
    rows, totals = [], {21: 0, 23: 0}
    for i, (rep, size, v) in enumerate(zip(reps, sizes, counts)):
        upper = {b: sum(v[:b + 1]) for b in (21, 23)}
        lower = {b: max(0, POP - upper[b]) for b in (21, 23)}
        for b in totals:
            totals[b] += size * lower[b]
        rows.append(dict(edge=rep.hex(), orbit_size=size, edge_trit_paths=path_hist[i],
                         endpoint_tuple_upper=upper, outside_route_lower_per_edge=lower))
    print(json.dumps(dict(scope='At most six alternating runs from any goal, full-state endpoints. '
                                'Lower bounds count states outside this restricted route only.',
                          full_board_bfs_histograms_match=True,
                          legal_states_per_edge=POP, paths_checked=path_count,
                          rows=rows, outside_route_lower_all_hard_edges=totals),
                     indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
