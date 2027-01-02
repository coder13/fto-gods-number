"""Conditional lower bounds on delay before edges first reach any goal frame."""
import json
from pathlib import Path
from math import factorial
from global_checker_outer_extension import rank10
from model import frames, moves, group_actions, step

def audit():
    # A full orbit has at most 576 framed positions. Lower-bound the number
    # of orbits in the near-edge stratum, then remove all early solutions.
    root = Path(__file__).parent/'results'
    hh = json.loads((root/'family-wave/edge-distance-projection.json').read_text())
    hist = [hh['weighted_histogram'][str(i)] for i in range(12)]
    assert sum(hist) == factorial(12)//2
    per_edge = 11520*(factorial(12)//6**4)**2
    assert per_edge % 576 == 0
    N = 654336112126691174304
    caps = {11:277856903658393281014,13:299250566911266163414,16:513525115575053984982}
    caps.update({12: 283887024162679282390, 14: 317097186656749371222, 15: 393967176111504637782})
    for p,c in group_actions():
        assert set(p[24:36]) == set(range(24,36))
        assert {step(c,step(x,p)) for x in frames} == set(frames)
        assert {step(m,p) for m in moves} == {step(p,m) for m in moves}
    with open('/private/tmp/fto-edge-dist.bin','rb') as f:
        for i,x in enumerate(frames):
            f.seek(rank10([x[24:36].index(j) for j in range(24,36)]))
            assert f.read(1) == bytes([12 if i else 0])
    for delay in range(1,11):
        candidates = []
        for s,cap in caps.items():
            k = min(11,s+1-delay)
            near = sum(hist[:k+1])*(per_edge//576) if k<11 else N
            candidates.append((max(0,near-cap),s,k))
        count,s,k = max(candidates)
        print(delay,s,k,count,f'{100*count/N:.6f}%')

if __name__=='__main__':
    audit()
