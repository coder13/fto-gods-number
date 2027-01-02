"""Bound all short anchor, two checkerboard end certificates at once."""
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from global_checker_cells import HIST,histogram
from global_checker_route import A,B
from inverse_six_test import conjugate
from model import frames,group_actions,step


def main():
    # Rebuild the distance histograms from the physical site actions.
    assert all(list(map(sum,zip(*histogram(f))))==HIST for f in (A,B))
    assert sum(HIST)==933120 and set(A)|set(B)==set(range(8)) and not set(A)&set(B)
    sym=Counter()
    for p,c in group_actions():
        t=conjugate(p)
        a={t[m]%8 for f in A for m in (f,f+8)}
        b={t[m]%8 for f in B for m in (f,f+8)}
        assert (a,b) in ((set(A),set(B)),(set(B),set(A)))
        assert all(step(c,step(f,p)) in frames for f in frames)
        sym['preserve' if a==set(A) else 'swap']+=1
    # An arbitrary middle of at most two turns can be absorbed into
    # the ends, except for a B turn followed by an A turn (or vice versa).
    # There are 64 such signed pairs. The cost never increases.
    def pairs(d):
        return sum(a*b for i,a in enumerate(HIST) for j,b in enumerate(HIST) if i+j<=d)
    pop=369600*11520*239500800
    bounds=[]
    for k in range(6):
        n=len(frames)*2*sum(16**j*(pairs(21-j)+64*pairs(19-j)) for j in range(k+1))
        bounds.append(dict(max_prefix=k,tuple_upper=str(n),ratio_to_one_slice=n/pop))
    print(json.dumps(dict(budget=21,full_named_slice=str(pop),symmetry=dict(sym),
        bounds=bounds,scope='Upper bound on distinct full states anywhere, including '
        'both checkerboard orders, all solved frames, all prefixes through k, and any '
        'middle of at most two turns. Paired actions preserve this family. '
        'A ratio below one rules out coverage of even one whole named slice. '
        'Conditional on the native legal product and group distance census.'),indent=2))


if __name__=='__main__':main()
