"""Exact charged membership in x H_A H_B H_A, with no fixed seams.

Recover A cores from the first center palette, B core from corners, and
trits from the edge. The remaining center palette is checked explicitly.
"""
from collections import defaultdict
from time import monotonic
import json
import random

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from family_wave_dual import check
from model import frames, play, undo


def act(x,p):
    return p.translate(x+bytes(256-len(x)))


class Unseamed:
    def __init__(self,a,b):
        self.a,self.b = a,b
        s,t = S
        ed = tuple(range(24,36))
        self.ac = [proj(p,s) for p in a.core]
        self.aci = [inv(p) for p in self.ac]
        self.bt = [proj(p,s) for p in b.trit]
        self.at = [proj(p,t) for p in a.trit]
        self.bc = [proj(p,t) for p in b.core]
        self.corner = {p[:24]:i for i,p in enumerate(b.core)}
        assert len(self.corner)==11520 and set(self.corner)=={p[:24] for p in a.core}
        unit = bytes(range(12))
        assert all(proj(p,s)==unit for p in a.trit+b.core)
        assert all(proj(p,t)==unit for p in a.core+b.trit)
        assert all(p[:24]==bytes(range(24)) for p in a.trit+b.trit)
        ae = [proj(p,ed) for p in a.trit]
        be = [proj(p,ed) for p in b.trit]
        assert all(proj(p,ed)==bytes(range(12)) for p in a.core+b.core)
        index = {p:i for i,p in enumerate(ae)}
        assert len(index)==81
        # For each middle trit and edge displacement recover every end pair.
        self.edges = defaultdict(list)
        for i,p in enumerate(ae):
            for j,q in enumerate(be):
                for k,r in enumerate(ae):
                    self.edges[mul(mul(p,q),r)].append((i,j,k))
        self.min_a = [min(a.depth[81*c+i] for c in range(11520)) for i in range(81)]
        self.min_b = [min(b.depth[81*c+i] for c in range(11520)) for i in range(81)]

    def find(self,x,y,budget):
        """Minimum price in this language, with a literal path or None."""
        a,b = self.a,self.b
        s,t = S
        xs,ys = bytes(x[h] for h in s),bytes(y[h] for h in s)
        xt,yt = bytes(x[h] for h in t),bytes(y[h] for h in t)
        edge = lambda z: bytes(c-24 for c in z[24:36])
        rel = mul(inv(edge(x)),edge(y))
        goal = next((p[:24] for p in a.core if act(x[:24],p[:24])==y[:24]),None)
        if goal is None:
            return None
        triples = defaultdict(list)
        for i,j,k in self.edges[rel]:
            if self.min_a[i]+self.min_b[j]+self.min_a[k]<=budget:
                triples[j].append((i,k))
        best = None
        for j,ik in triples.items():
            back = defaultdict(list)
            for d,p in enumerate(self.aci):
                back[act(ys,p)].append(d)
            for c,p in enumerate(self.ac):
                z = act(act(xs,p),self.bt[j])
                for d in back.get(z,()):
                    # A1 * B * A2 has the unique required corner action.
                    mid = mul(mul(inv(a.core[c][:24]),goal),inv(a.core[d][:24]))
                    cb = self.corner.get(mid)
                    if cb is None:
                        continue
                    db = b.depth[81*cb+j]
                    for i,k in ik:
                        cost = a.depth[81*c+i]+db+a.depth[81*d+k]
                        if cost>budget or (best is not None and cost>=best[0]):
                            continue
                        if act(act(act(xt,self.at[i]),self.bc[cb]),self.at[k])!=yt:
                            continue
                        path = a.path(81*c+i)+b.path(81*cb+j)+a.path(81*d+k)
                        assert len(path)==cost and play(x,path)==y
                        best = cost,path
        return best


def main():
    start = monotonic()
    a,b = End(A),End(B)
    solver = Unseamed(a,b)
    setup = monotonic()-start
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    anchor = selection['chosen']
    w = tuple(int(c,16) for c in anchor['word'])
    x = play(frames[anchor['frame']],w)
    assert len(w)==2
    # Compare minimum prices to a separate direct enumeration at small cost.
    small = [(i,d) for i,d in enumerate(a.depth) if d<=2]
    brute = {}
    for i,di in small:
        for j,dj in small:
            if di+dj>2: continue
            for k,dk in small:
                if di+dj+dk>2: continue
                y = play(x,a.path(i)+b.path(j)+a.path(k))
                brute[y] = min(brute.get(y,100),di+dj+dk)
    rng = random.Random(31001)
    for y in rng.sample(sorted(brute),12):
        found = solver.find(x,y,2)
        assert found and found[0]==brute[y]
    for _ in range(8):
        y = play(x,[rng.randrange(16) for _ in range(9)])
        found = solver.find(x,y,2)
        assert (found[0] if found else None)==brute.get(y)
    fiber = json.loads((ROOT/'results/global-checker-three-run-fiber.json').read_text())
    examples = []
    times = []
    # Previously certified members of the fixed-seam family, chosen in file order.
    for row in fiber['examples'][:2]:
        y = bytes.fromhex(row['state'])
        t0 = monotonic()
        found = solver.find(x,y,21-len(w))
        times.append(round(monotonic()-t0,3))
        if found:
            cost,path = found
            sol = undo(path)+undo(w)
            check(y,sol,21)
            examples.append(dict(state=y.hex(),cost=len(sol),solution=''.join(format(m,'x') for m in sol)))
        else:
            examples.append(dict(state=y.hex(),member=False))
    # Independent planted full-site positive with a known charged path.
    pool = [(i,d) for i,d in enumerate(a.depth) if d<=4]
    i,j,k = [rng.choice(pool)[0] for _ in range(3)]
    path = a.path(i)+b.path(j)+a.path(k)
    y = play(x,path)
    t0 = monotonic()
    found = solver.find(x,y,len(path))
    elapsed = monotonic()-t0
    assert found and found[0]<=len(path)
    check(y,undo(found[1])+undo(w),21)
    return dict(slice=selection['slice'],anchor=anchor['word'],budget=21,
        setup_seconds=round(setup,3),shallow_states=len(brute),
        shallow_positive_checks=12,shallow_random_checks=8,
        query_seconds=times,prior_examples=examples,
        planted=dict(state=y.hex(),known_route_cost=len(path)+len(w),
          recovered_cost=found[0]+len(w),solution=''.join(format(m,'x') for m in undo(found[1])+undo(w)),
          seconds=round(elapsed,3)),seconds=round(monotonic()-start,3),
        scope='Exact membership for one anchor and the unseamed A-B-A language. '
              'Prior examples are individual targets, not a coverage estimate. '
              'Failure excludes this route only.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
