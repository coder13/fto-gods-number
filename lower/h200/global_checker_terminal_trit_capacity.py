"""Target-owned terminal-trit bound for priced alternating templates.

A template fixes the frame, order and all but at most five trits.
The final run must have a free trit and be on the selected center side.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
from global_checker_route import A, B, End
from global_checker_guard_slice_seeds import S

ROOT = Path(__file__).resolve().parent
ONE = (1,) + (0,)*21

def mul(a,b):
    return tuple(sum(a[c-d]*b[d] for d in range(min(c,len(b)-1)+1)
                     if c-d < len(a)) for c in range(22))

def product(polys):
    p = ONE
    for q in polys:
        p = mul(p,q)
    return p

def main():
    manifest = ROOT/'results/global-checker-guard-selected-slices.json'
    gate = ROOT/'center-fibers-audit/boundary-b/revised-gate-bound.json'
    data = json.loads(manifest.read_text())
    bounds = json.loads(gate.read_text())
    ends = {0:End(B), 1:End(A)}
    counts = {}
    for side,e in ends.items():
        counts[side] = Counter((r%81,d) for r,d in enumerate(e.depth) if d)
    types = [sorted(tuple(counts[s][t,d] for d in range(12))
                    for t in range(81)) for s in (0,1)]
    assert types[0] == types[1]
    m = tuple(max(counts[s][t,d] for s in (0,1) for t in range(81))
              for d in range(12))
    h = tuple(sum(counts[0][t,d] for t in range(81)) for d in range(12))
    rows = []
    for row in data['rows']:
        s = row['side']
        for item in row['color_orbits']:
            x = bytes.fromhex(item['representative'])
            palette = dict(zip(S[s],x))
            # A target palette's trit stabilizer, checked directly.
            stab = sum(all(palette[p[i]] == palette[i] for i in S[s])
                       for p in ends[s].trit)
            faces = {(i-36)//3 for i in S[s]}
            mono = sum(len({palette[i] for i in range(36+3*f,39+3*f)}) == 1
                       for f in faces)
            assert stab == 3**mono
            # At fixed prefix the valid terminal trits form a coset of
            # the target stabilizer. At each price use the largest stab
            # trit counts, independent of which coset is realized.
            q = tuple(sum(sorted((counts[s][t,d] for t in range(81)),
                                 reverse=True)[:stab]) for d in range(12))
            best = (0,0)
            for k in range(8,22):
                # Four free prefix trits, other prefix trits fixed.
                # The final free trit is charged by q.
                prefix = product([h]*4 + [m]*(k-5))
                n = sum(prefix[c]*sum(q[1:min(4,21-c)+1])
                        for c in range(17,21))
                if n > best[0]:
                    best = (n,k)
            hard = bounds['minimum_after']
            upper,k = best
            rows.append(dict(side=s, palette=x.hex(), monochrome_faces=mono,
                             trit_stabilizer=stab, upper=upper,
                             maximizing_runs=k, hard_minimum=hard,
                             necessary_templates=(hard+upper-1)//upper))
    assert len(rows)==24 and all(r['upper'] < r['hard_minimum'] for r in rows)
    out = dict(source_sha256={p.name:sha256(p.read_bytes()).hexdigest()
                              for p in (manifest,gate)},
               budget=21, prefix_minimum=17, terminal_maximum=4,
               scope='Fixed frame, initial board, trit positions and at most '
                     'five free trits including the final run. The final board '
                     'is the selected center side. At least eight nonempty runs. '
                     'Bound applies only to the hard region outside the short '
                     'run and short head catalogues. No states certified.',
               rows=rows)
    (ROOT/'results/global-checker-terminal-trit-capacity.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print('stabilizers',dict(Counter(r['trit_stabilizer'] for r in rows)))
    print('upper bounds',dict(Counter(r['upper'] for r in rows)))

if __name__ == '__main__':
    main()
