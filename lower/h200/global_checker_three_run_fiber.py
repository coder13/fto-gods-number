"""Find a large certified B-core fiber in a named slice of x A U B V A."""
from collections import Counter
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from family_wave_dual import check
from model import frames, identity, play, step, undo


def main():
    start = monotonic()
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    rid, anchor = selection['slice'], selection['chosen']
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    target = [bytes.fromhex(o['representative']) for r in plan['rows']
              for o in r['color_orbits']][rid]
    w = tuple(int(c,16) for c in anchor['word'])
    x = play(frames[anchor['frame']],w)
    a,b = End(A),End(B)
    u,v = (3,0),(0,3)
    up,vp = play(identity,u),play(identity,v)
    s,t = S
    xs,xt = bytes(x[i] for i in s),bytes(x[i] for i in t)
    ac = [proj(p,s) for p in a.core]
    at = [proj(p,t) for p in a.trit]
    bt = [proj(p,s) for p in b.trit]
    assert all(proj(p,s)==bytes(range(12)) for p in a.trit)
    assert all(proj(p,t)==bytes(range(12)) for p in a.core+b.trit)
    assert all(proj(p,s)==bytes(range(12)) for p in b.core)
    # Fix the two cheapest trits for each A core. Only retain fibers whose
    # B-core action on the intervening palette is free.
    cheapest = [min(range(81),key=lambda i:a.depth[81*c+i]) for c in range(11520)]
    free = [len({act(act(act(xt,at[i]),proj(up,t)),proj(p,t))
                 for p in b.core})==11520 for i in range(81)]
    back = {act(target,inv(p)):c for c,p in enumerate(ac)}
    assert len(back)==11520
    us,vs,ut = proj(up,s),proj(vp,s),proj(up,t)
    cum = [[sum(b.depth[81*c+j]<=d for c in range(11520)) for d in range(12)]
           for j in range(81)]
    best = None
    for c1,p in enumerate(ac):
        before = act(act(xs,p),us)
        i = cheapest[c1]
        if not free[i]:
            continue
        for j,q in enumerate(bt):
            c2 = back.get(act(act(before,q),vs))
            if c2 is None:
                continue
            k = cheapest[c2]
            fixed = len(w)+len(u)+len(v)+a.depth[81*c1+i]+a.depth[81*c2+k]
            budget = 21-fixed
            n = 0 if budget<0 else cum[j][min(11,budget)]
            item = (n,-fixed,c1,c2,i,j,k)
            if best is None or item>best:
                best = item
    n,negfixed,c1,c2,i,j,k = best
    assert n>0 and free[i]
    fixed = -negfixed
    bank = set()
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            y = bytes.fromhex(line.split()[1])
            if bytes(y[h] for h in s)==target:
                bank.add(y)
    seen,prices,examples = set(),Counter(),[]
    p1,p2 = a.path(81*c1+i)+list(u),list(v)+a.path(81*c2+k)
    for cb in range(11520):
        if fixed+b.depth[81*cb+j]>21:
            continue
        path = p1+b.path(81*cb+j)+p2
        y = play(x,path)
        assert bytes(y[h] for h in s)==target and y not in seen
        seen.add(y)
        prices[len(w)+len(path)] += 1
        sol = undo(path)+list(undo(w))
        assert play(y,sol) in frames
        if len(examples)<8:
            check(y,sol,21)
            examples.append(dict(state=y.hex(),solution=''.join(format(m,'x') for m in sol)))
    assert len(seen)==n
    return dict(slice=rid,anchor=anchor['word'],seams=[list(u),list(v)],
        cores=[c1,c2],trits=[i,j,k],fixed_cost=fixed,
        middle_core_free=True,states=n,prices=dict(sorted(prices.items())),
        frozen_overlap=len(seen&bank),new_vs_frozen=len(seen-bank),
        examples=examples,seconds=round(monotonic()-start,3),
        scope='One fiber with fixed A cores and trits, varying affordable B cores. '
        'Overlap with other constructed families remains unmeasured.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
