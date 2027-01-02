"""Target-owned terminal core bound for priced alternating templates."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
from global_checker_route import A, B, End
from global_checker_guard_slice_seeds import S
from global_checker_terminal_trit_capacity import product

ROOT = Path(__file__).resolve().parent

def main():
    manifest = ROOT/'results/global-checker-guard-selected-slices.json'
    gate = ROOT/'center-fibers-audit/boundary-b/revised-gate-bound.json'
    data = json.loads(manifest.read_text())
    bounds = json.loads(gate.read_text())
    rows = []
    for side, end in ((0,End(A)), (1,End(B))):
        sites = S[side]
        perms = [bytes(sites.index(p[i]) for i in sites) for p in end.core]
        index = {p:i for i,p in enumerate(perms)}
        assert len(index) == 11520
        weights = [Counter(d for d in end.depth[81*c:81*c+81] if d)
                   for c in range(11520)]
        h = tuple(sum(w[d] for w in weights) for d in range(12))
        m = tuple(max(sum(end.depth[81*c+t] == d for c in range(11520))
                      for t in range(81)) if d else 0 for d in range(12))
        for row in data['rows']:
            if row['side'] != side: continue
            for item in row['color_orbits']:
                x = bytes.fromhex(item['representative'])
                stab = [p for p in perms if bytes(x[i] for i in p) == x]
                assert 1 <= len(stab) <= 18
                # Check the coset orientation directly on three planted
                # source palettes, independently of the partition loop.
                for g in (perms[0], perms[1], perms[-1]):
                    gi = bytes(g.index(i) for i in range(12))
                    src = bytes(x[i] for i in gi)
                    direct = {p for p in perms if bytes(src[i] for i in p) == x}
                    expected = {bytes(g[i] for i in p) for p in stab}
                    assert direct == expected
                seen = set()
                q = [0]*12
                cosets = 0
                for g in perms:
                    if g in seen: continue
                    coset = {bytes(g[i] for i in p) for p in stab}
                    assert len(coset)==len(stab) and not (seen & coset)
                    seen.update(coset)
                    w = sum((weights[index[p]] for p in coset), Counter())
                    for d in range(1,12): q[d] = max(q[d],w[d])
                    cosets += 1
                assert len(seen)==11520 and cosets*len(stab)==11520
                best = (0,0)
                for k in range(8,22):
                    prefix = product([h]*4 + [m]*(k-5))
                    n = sum(prefix[c]*sum(q[1:min(4,21-c)+1])
                            for c in range(17,21))
                    if n>best[0]: best=(n,k)
                upper,k = best
                hard = bounds['minimum_after']
                rows.append(dict(side=side,palette=x.hex(),
                                 core_stabilizer=len(stab), terminal_price_upper=q,
                                 upper=upper,maximizing_runs=k,
                                 hard_minimum=hard,
                                 necessary_templates=(hard+upper-1)//upper))
    assert len(rows)==24
    out=dict(source_sha256={p.name:sha256(p.read_bytes()).hexdigest()
                            for p in (manifest,gate)},
             budget=21,prefix_minimum=17,terminal_maximum=4,
             scope='Fixed frame, starting board, free trit locations and at most '
                   'five free trits including the final run. Final board has '
                   'its core acting on the selected center side. At least eight '
                   'nonempty runs. Upper counts action tuples only.',rows=rows)
    (ROOT/'results/global-checker-terminal-core-capacity.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print('stabilizers',dict(Counter(r['core_stabilizer'] for r in rows)))
    print('upper range',min(r['upper'] for r in rows),max(r['upper'] for r in rows))
    print('hard minimum',bounds['minimum_after'])

if __name__ == '__main__': main()
