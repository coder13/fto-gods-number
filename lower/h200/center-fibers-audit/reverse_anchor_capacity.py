"""Orbit-filtered upper bounds for B-middle-A routes to named center slices."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import act, proj
from global_checker_route import A, B, End
from model import allow, frames, moves, solved, step


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--middle', type=int, choices=(5, 6, 7, 8), default=6)
    args = ap.parse_args()
    started = monotonic()
    a, b = End(A), End(B)
    sites = S[0]
    assert all(proj(p, sites) == bytes(range(12)) for p in b.core + a.trit)
    colors = sorted({solved[i] for i in sites})
    def code(row):
        assert sorted(Counter(row).values()) == [3]*4
        return sum(colors.index(c) << (2*i) for i, c in enumerate(row))
    def perm(p):
        return ' '.join(map(str, p))
    generators = [proj(moves[m], sites) for f in A for m in (f, f+8)]
    core_set = {proj(p, sites) for p in a.core}
    assert len(core_set) == 11520
    assert all(p in core_set for p in generators)
    manifest = json.loads((HERE.parent/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [(r['side'], bytes.fromhex(o['representative']))
               for r in manifest['rows'] for o in r['color_orbits']]
    assert len(targets) == 24 and all(s == 0 for s, _ in targets)
    depth = {f: 0 for f in frames}
    layer = list(depth)
    for d in range(1, 5):
        following = []
        for x in layer:
            for m in moves:
                y = step(x, m)
                if y not in depth:
                    depth[y] = d
                    following.append(y)
        layer = following
    anchors = Counter((d, code(bytes(x[i] for i in sites))) for x, d in depth.items())
    # Fix B's trit. Maximize over the compatible final A core to bound
    # prices without assuming every compatible core has the same cost.
    ah = [Counter(a.depth[81*c+t] for t in range(81)) for c in range(11520)]
    ah = {tuple(sorted(h.items())) for h in ah}
    bh = [Counter(b.depth[81*c+t] for c in range(11520)) for t in range(81)]
    caps = [[max(sum(n * sum(v for e,v in bh[t].items() if e <= budget-d)
                       for d,n in h) for h in ah) for budget in range(24)]
            for t in range(81)]
    lines = [str(args.middle)]
    lines += [perm(proj(m, sites)) for m in moves]
    lines += ['8'] + [perm(p) for p in generators]
    lines += [perm(proj(p, sites)) for p in b.trit]
    lines += [' '.join(map(str, allow)), str(len(targets))]
    lines += [str(code(z)) for _,z in targets]
    lines += [str(len(anchors))]
    lines += [f'{d} {c} {n}' for (d,c),n in sorted(anchors.items())]
    lines += [perm(row) for row in caps]
    with tempfile.TemporaryDirectory(prefix='fto-reverse-orbit-') as tmp:
        exe = Path(tmp)/'count'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'reverse_anchor_capacity.cpp'),
                        '-o',str(exe)],check=True)
        run = subprocess.run([str(exe)],input='\n'.join(lines)+'\n',text=True,
                             capture_output=True,check=True)
    output = run.stdout.splitlines()
    no = int(output[0].split()[1])
    values = {}
    for line in output[1:]:
        r, budget, radius, d, n = map(int, line.split())
        values[r,budget,radius,d] = n
    # Independently enumerate the first two middle turns from the goals.
    # Compare the weighted endpoint count with the projected DP.
    pm = [proj(m, sites) for m in moves]
    pt = [proj(p, sites) for p in b.trit]
    shallow = [Counter() for _ in range(3)]
    for f in frames:
        z = bytes(f[i] for i in sites)
        for t, p in enumerate(pt):
            y = act(z, p)
            shallow[0][t, y] += 1
            for m in range(16):
                v = act(y, pm[m])
                shallow[1][t, v] += 1
                for n in range(16):
                    if allow[16*m+n]:
                        shallow[2][t, act(v, pm[n])] += 1
    for r, (_, target) in enumerate(targets):
        orbit = {act(target, p) for p in core_set}
        stabilizer = 11520 // len(orbit)
        for budget in (21, 23):
            for d in range(3):
                direct = sum(n * caps[t][budget-d] * stabilizer
                             for (t, z), n in shallow[d].items() if z in orbit)
                assert direct == values[r,budget,0,d], (r, budget, d)
    pop = 369600 * 11520 * 239500800
    rows = []
    for r,(_,z) in enumerate(targets):
        radii = {}
        for radius in range(5):
            budgets = {}
            for budget in (21,23):
                exact = [values[r,budget,radius,d] for d in range(args.middle+1)]
                cumulative, total = [], 0
                for n in exact:
                    total += n
                    cumulative.append(str(total))
                budgets[str(budget)] = dict(upper_by_middle=cumulative,
                    fraction_at_max=total/pop)
            radii[str(radius)] = budgets
        rows.append(dict(slice=r,target=z.hex(),radii=radii))
    print(json.dumps(dict(scope='Upper bound for B-middle-A routes from all anchors '
        'within four moves. A-core orbit membership and stabilizer multiplicity are exact. '
        'Endpoint prices are maximized over compatible core choices, and collisions count repeatedly.',
        full_slice=str(pop),max_middle=args.middle,palette_orbits=no,slices=rows,
        seconds=round(monotonic()-started,3)),indent=2))


if __name__ == '__main__':
    main()
