"""Independent shallow full-action check of the partition and color quotient."""
from collections import Counter
from pathlib import Path
import json
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, mul, proj
from global_checker_interleaved_projection import quotient, norm
from global_checker_route import A, B, End
from global_checker_segment_supply import prepare
from model import frames, group_actions, identity, moves


def short_bank(faces):
    letters = [moves[f+s] for f in faces for s in (0, 8)]
    seen = {identity: 0}
    layer = [identity]
    for d in range(1, 4):
        nxt = []
        for p in layer:
            for m in letters:
                q = mul(p, m)
                if q not in seen:
                    seen[q] = d
                    nxt.append(q)
        layer = nxt
    return [(proj(p, S[0]), d) for p,d in seen.items() if d]


def main():
    _, index, _, _, _ = quotient(0)
    group = [(p,c) for p,c in group_actions() if {p[i] for i in S[0]} == set(S[0])]
    targets = sorted({index[norm(bytes(f[i] for i in S[0]))] for f in frames} |
                     {index[norm(act(bytes(frames[0][i] for i in S[0]), proj(m, S[0])))]
                      for m in moves})
    data, _ = prepare(0, [End(A), End(B)])
    data += str(len(targets)) + '\n' + ' '.join(map(str, targets)) + '\n1 3 4 2\n'
    with tempfile.TemporaryDirectory(prefix='fto-head-projection-audit-') as td:
        exe = str(Path(td) / 'count')
        subprocess.run(['c++', '-O2', '-std=c++17', str(ROOT / 'global_checker_long_head_projection.cpp'),
                        '-o', exe], check=True, timeout=30)
        raw = subprocess.run([exe], input=data, text=True, capture_output=True,
                             check=True, timeout=45).stdout
    projected = {(int(s),int(k),targets[int(j)],int(b),int(c)):int(n)
                 for s,k,j,b,c,n in (line.split() for line in raw.splitlines())}
    banks = [short_bank(A), short_bank(B)]
    direct = Counter()
    colored = {}
    for first in (0, 1):
        for k in (2, 3):
            counts = Counter()
            for f in frames:
                def visit(x, ds, cost):
                    if len(ds) == k:
                        for b in (3, 4):
                            for cap in (1, 2):
                                if cost <= b and ds[-1] <= cap:
                                    counts[b,cap,x] += 1
                        return
                    side = (first+len(ds)) % 2
                    for p,d in banks[side]:
                        if cost+d+(k-len(ds)-1) <= 4:
                            visit(act(x,p), ds+(d,), cost+d)
                visit(bytes(f[i] for i in S[0]), (), 0)
            for b in (3, 4):
                for cap in (1, 2):
                    for (bb,cc,pal),n in counts.items():
                        if (bb,cc) != (b,cap): continue
                        orbit = index[norm(pal)]
                        direct[first,k,orbit,b,cap] += n
                    for orbit in targets:
                        assert direct[first,k,orbit,b,cap] == 12*projected[first,k,orbit,b,cap]
            colored[first,k] = counts
    checks = 0
    for (first,k), counts in colored.items():
        for (b,cap,pal),n in list(counts.items())[::137]:
            d = dict(zip(S[0],pal))
            images = {bytes(c[d[p[i]]] for i in S[0]) for p,c in group}
            assert all(counts[b,cap,q] == n for q in images)
            checks += 1
    result = dict(projected_comparisons=len(projected), named_orbit_controls=checks,
                  max_total_price=4, frames=len(frames), scope='Shallow full-labelled '
                  'enumeration checks projected tuple mass and named-palette equivariance.')
    (ROOT / 'results/global-checker-long-head-projection-audit.json').write_text(json.dumps(result, indent=2)+'\n')
    print(result)


if __name__ == '__main__':
    main()
