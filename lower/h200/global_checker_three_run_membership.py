"""Exact full-state membership in x H_A U H_B V H_A.

U and V are fixed physical words. Prices are additive at the run boundaries.
The two center palettes, edges and corners recover the remaining factors.
"""
from collections import defaultdict
from functools import lru_cache
import json
import random
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from family_wave_dual import check
from model import identity, play, solved, step, undo


class ThreeRun:
    def __init__(self,a,b,u,v):
        self.a,self.b,self.u,self.v = a,b,tuple(u),tuple(v)
        up,vp = play(identity,u),play(identity,v)
        s,t = S
        ed = tuple(range(24,36))
        self.us,self.vs = proj(up,s),proj(vp,s)
        self.ut,self.vt = proj(up,t),proj(vp,t)
        self.a_s = [proj(p,s) for p in a.core]
        self.at_s = [proj(p,s) for p in a.trit]
        self.at_t = [proj(p,t) for p in a.trit]
        self.bt_s = [proj(p,s) for p in b.trit]
        self.b_t = [proj(p,t) for p in b.core]
        self.up,self.vp = up[:24],vp[:24]
        assert all(p==bytes(range(12)) for p in self.at_s)
        assert len({proj(p,t) for p in a.core})==1
        assert len({proj(p,s) for p in b.core})==1
        assert len({proj(p,t) for p in b.trit})==1
        assert all(p[:24]==identity[:24] for p in a.trit+b.trit)
        self.corners = {p[:24]:i for i,p in enumerate(a.core)}
        assert len(self.corners)==11520
        assert {p[:24] for p in b.core}==set(self.corners)
        assert self.up in self.corners and self.vp in self.corners
        ae,be = [proj(p,ed) for p in a.trit],[proj(p,ed) for p in b.trit]
        ue,ve = proj(up,ed),proj(vp,ed)
        self.edge_first = defaultdict(list)
        for i,p in enumerate(ae):
            for j,q in enumerate(be):
                self.edge_first[mul(mul(p,ue),q)].append((i,j))
        self.edge_tail = [inv(mul(ve,p)) for p in ae]

    def find(self,x,y,budget):
        """Return a minimum-price factor witness, or None after exhaustion."""
        a,b = self.a,self.b
        s,t = S
        xs,xt = bytes(x[i] for i in s),bytes(x[i] for i in t)
        ys,yt = bytes(y[i] for i in s),bytes(y[i] for i in t)
        def edge(z): return bytes(c-24 for c in z[24:36])
        rel = mul(inv(edge(x)),edge(y))
        goal_corner = next((p[:24] for p in a.core if act(x[:24],p[:24])==y[:24]),None)
        if goal_corner is None:
            return None
        best = None
        @lru_cache(None)
        def b_preimage(i,k):
            start = act(act(xt,self.at_t[i]),self.ut)
            end = act(act(yt,inv(self.at_t[k])),inv(self.vt))
            return tuple(c for c,p in enumerate(self.b_t) if act(start,p)==end)
        for k,tail in enumerate(self.edge_tail):
            for i,j in self.edge_first.get(mul(rel,tail),()):
                for cb in b_preimage(i,k):
                    # The corner equation determines the last A core for each
                    # first A core. All trits fix corners.
                    middle_corner = mul(mul(self.up,b.core[cb][:24]),self.vp)
                    for c1,p in enumerate(a.core):
                        prefix = mul(p[:24],middle_corner)
                        c2 = self.corners.get(mul(inv(prefix),goal_corner))
                        if c2 is None:
                            continue
                        cost = (len(self.u)+len(self.v)+a.depth[81*c1+i]
                                +b.depth[81*cb+j]+a.depth[81*c2+k])
                        if cost>budget or (best is not None and cost>=best[0]):
                            continue
                        middle_s = mul(mul(self.us,self.bt_s[j]),self.vs)
                        if act(act(act(xs,self.a_s[c1]),middle_s),self.a_s[c2])!=ys:
                            continue
                        path = (a.path(81*c1+i)+list(self.u)+b.path(81*cb+j)
                                +list(self.v)+a.path(81*c2+k))
                        assert len(path)==cost and play(x,path)==y
                        best = (cost,path)
        return best


def main():
    started = monotonic()
    a,b = End(A),End(B)
    u,v = (3,0),(0,3)
    solver = ThreeRun(a,b,u,v)
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    anchor = selection['chosen']
    w = tuple(int(c,16) for c in anchor['word'])
    from model import frames
    x = play(frames[anchor['frame']],w)
    rng = random.Random(20270101)
    def actions(end,limit):
        return [(i,d) for i,d in enumerate(end.depth) if d<=limit]
    small_a,small_b = actions(a,3),actions(b,3)
    # Independent direct enumeration of all products with endpoint price <=3.
    brute = {}
    for i,di in small_a:
        for j,dj in small_b:
            if di+dj>3: continue
            for k,dk in small_a:
                if di+dj+dk>3: continue
                y = play(x,a.path(i)+list(u)+b.path(j)+list(v)+a.path(k))
                d = len(u)+len(v)+di+dj+dk
                brute[y] = min(brute.get(y,100),d)
    controls = []
    for y in rng.sample(sorted(brute),min(24,len(brute))):
        found = solver.find(x,y,7)
        assert found is not None and found[0]==brute[y]
    for _ in range(12):
        y = play(x,[rng.randrange(16) for _ in range(12)])
        found = solver.find(x,y,7)
        assert (found[0] if found else None)==brute.get(y)
    affordable_a,affordable_b = actions(a,5),actions(b,5)
    for _ in range(8):
        i,j,k = (rng.choice(pool)[0] for pool in (affordable_a,affordable_b,affordable_a))
        path = a.path(i)+list(u)+b.path(j)+list(v)+a.path(k)
        # Keep a spread of affordable examples without selecting by outcome.
        assert len(path)<=21
        y = play(x,path)
        found = solver.find(x,y,21)
        assert found is not None and found[0]<=len(path)
        sol = undo(found[1])+list(undo(w))
        check(y,sol,23)
        controls.append(dict(state=y.hex(),solution=''.join(format(m,'x') for m in sol),
                             route_cost=found[0],anchor_cost=len(w)))
    return dict(seams=[list(u),list(v)],shallow_endpoint_budget=3,
        shallow_distinct_states=len(brute),positive_shallow_checks=min(24,len(brute)),
        random_shallow_checks=12,full_budget=21,full_controls=controls,
        seconds=round(monotonic()-started,3),scope='Exact membership and minimum cost '
        'for one fixed anchor and fixed U,V in the stated route language. '
        'No claim about untested target states or whole-slice coverage.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
