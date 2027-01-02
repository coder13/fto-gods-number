"""Find selected-slice states within two turns of the depth-23 control.

The native A22 exclusion implies a conditional lower bound of 21 on
these states. This is a small boundary set, not an exhaustive hard-state
search. The paired symmetry transports the complete state and control.
"""
from itertools import product
import gzip,json,hashlib
from global_checker_guard_slice_seeds import ROOT,S,inv,transform,key
from model import moves,group_actions,play,solved,frames,step

def main():
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    group=group_actions();lookup={}
    for rid,(s,col) in enumerate(reps):
        d=dict(zip(S[s],col))
        for gi,(p,c) in enumerate(group):
            t=next(t for t in range(2) if p[S[t][0]] in d)
            k=(t,bytes(c[d[p[i]]] for i in S[t]))
            if k in lookup:assert lookup[k][0]==rid
            else:lookup[k]=(rid,gi)
    verified={}
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            rid,h,w=line.split();verified[(int(rid),bytes.fromhex(h))]=w
    a=bytes.fromhex((ROOT/'results/single-target/A.tsv').read_text().split()[1])
    w=[int(c,16) for c in json.loads((ROOT/'results/single-target/A23.json').read_text())['result']['scramble']]
    assert len(w)==23 and play(solved,w)==a
    rows={}
    for d in range(3):
        for w in product(range(16),repeat=d):
            t=play(a,w)
            for s in range(2):
                hit=lookup.get(key(t,s))
                if hit is None:continue
                assert d==2, 'conditional conflict with the selected <=21 premise'
                rid,gi=hit;p,c=group[gi];pi,ci=inv(p),inv(c)
                u=transform(t,pi,ci);hard=transform(a,pi,ci)
                cm=[moves.index(step(inv(pi),step(m,pi))) for m in moves]
                route=[cm[m] for m in w]
                assert play(hard,route)==u and key(u,reps[rid][0])==reps[rid]
                rows.setdefault((rid,u),dict(slice=rid,state=u.hex(),control=hard.hex(),
                    control_to_state=''.join(format(m,'x') for m in route),
                    control_transport=gi,known_21=verified.get((rid,u))))
    data=[v for _,v in sorted(rows.items())]
    return dict(scope='Conditional on native A22 exclusion, each listed state needs at least 21 turns. '
        'A known_21 word certifies equality; absence is unresolved.',
        states=len(data),by_slice=[sum(r['slice']==i for r in data) for i in range(len(reps))],
        certified_exact21=sum(r['known_21'] is not None and len(r['known_21'])==21 for r in data),
        rows=data)
if __name__=='__main__':print(json.dumps(main(),indent=2))
