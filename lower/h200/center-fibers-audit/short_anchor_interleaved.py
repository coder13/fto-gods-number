"""Exact charged interleaved family from the solved anchor, on named slices.

Uses the independent native factor census of global_checker_interleaved_fiber.
Counts are per side and per fixed anchor. Different rows may overlap.
"""
from collections import Counter
import json
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_interleaved_fiber import act, hist, inv, mul, proj
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import moves,play,solved,undo
from family_wave_dual import check


def census(x,anchor_word,left,right,side,reps):
    sites=S[side]; edges=tuple(range(24,36))
    def restrict(p):return proj(p,sites)
    ta={proj(p,edges) for p in left.trit}
    tb={proj(p,edges) for p in right.trit}
    assert len(ta)==len(tb)==81
    assert len({act(bytes(x[i] for i in sites),restrict(p)) for p in left.core})==11520
    assert len({restrict(p) for p in left.trit})==1
    assert len({restrict(p) for p in right.core})==1
    assert len({restrict(p) for p in right.trit})==81
    assert len({act(x[:24],p[:24]) for p in right.core})==11520
    assert all(p[24:36]==bytes(edges) for p in left.core+right.core)
    assert all(p[:24]==bytes(range(24)) for p in left.trit+right.trit)
    middles=[]; cosets=set(); products_seen=set()
    for b in right.moves:
        for a in left.moves:
            u=play(bytes(range(60)),(b,a)); ue=proj(u,edges)
            assert ta & {mul(mul(ue,p),inv(ue)) for p in tb}=={bytes(range(12))}
            products=frozenset(mul(mul(p,ue),q) for p in ta for q in tb)
            key=min(products)
            if key in cosets:
                assert products in products_seen
                continue
            assert not any(products & old for old in products_seen)
            cosets.add(key);products_seen.add(products)
            middles.append(((b,a),u))
    assert len(middles)==49
    ha,hb=hist(left,sites),hist(right,sites)
    initial=bytes(x[i] for i in sites)
    lookup={act(initial,p):v for p,v in ha.items()}
    ci={act(initial,restrict(p)):i for i,p in enumerate(left.core)}
    ti={restrict(p):i for i,p in enumerate(right.trit)}
    assert len(lookup)==len(ci)==11520 and len(ti)==len(hb)==81
    best_l=[min(range(81),key=lambda t:left.depth[81*c+t]) for c in range(11520)]
    best_r=[min(range(11520),key=lambda c:right.depth[81*c+t]) for t in range(81)]
    budget=21-len(anchor_word)-2
    out=[]
    for rid,target in reps:
        costs=Counter(); best=None
        for word,u in middles:
            for p,bhist in hb.items():
                before=act(act(target,inv(p)),inv(restrict(u)))
                ahist=lookup.get(before)
                if ahist is None:continue
                ca,ib=ci[before],ti[p]
                ia,cb=best_l[ca],best_r[ib]
                da,db=left.depth[81*ca+ia],right.depth[81*cb+ib]
                candidate=(len(anchor_word)+2+da+db,word,ca,ia,cb,ib)
                if candidate[0]<=21 and (best is None or candidate<best):best=candidate
                for i,n in enumerate(ahist):
                    if n:
                        for j,m in enumerate(bhist):
                            if m and i+j<=budget:costs[len(anchor_word)+2+i+j]+=n*m
        example=None
        if best is not None:
            cost,word,ca,ia,cb,ib=best
            path=left.path(81*ca+ia)+list(word)+right.path(81*cb+ib)
            y=play(x,path); solution=undo(path)+list(anchor_word)
            assert len(solution)==cost and bytes(y[i] for i in sites)==target
            check(y,solution,21)
            example=dict(state=y.hex(),solution=''.join(format(m,'x') for m in solution))
        n=sum(costs.values()); full=369600*11520*239500800
        assert 0<=n<=full and bool(n)==bool(example)
        out.append(dict(slice=rid,states=n,remaining=full-n,
                        costs=dict(sorted(costs.items())),example=example))
    return out


def main():
    start=time.monotonic()
    manifest=json.loads((HERE.parent/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in manifest['rows'] for o in r['color_orbits']]
    assert len(reps)==24
    left,right=End(A),End(B)
    rows=[]
    for side in range(2):
        a,b=(left,right) if side==0 else (right,left)
        rows.extend(census(solved,[],a,b,side,[(i,t) for i,(s,t) in enumerate(reps) if s==side]))
    print(json.dumps(dict(anchor='solved',anchor_cost=0,budget=21,slices=sorted(rows,key=lambda r:r['slice']),
                          seconds=round(time.monotonic()-start,3),
                          scope='Exact per named slice for one anchor and one order per side. '
                          'Rows can overlap. No historical reconciliation or whole-slice claim.'),indent=2))


if __name__=='__main__':main()
