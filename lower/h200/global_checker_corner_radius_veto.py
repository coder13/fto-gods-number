"""Veto arbitrary corner-only residuals after a charged alignment.

An exhaustive 4+4 projection test establishes the native premise that a
nontrivial corner-only visible correction costs at least nine turns. The
capacity bound grants *all* corner configurations at that minimum cost.
"""
from collections import Counter
import json
from model import allow, identity, moves, rotations, solved, step
from extend23 import rename

def main():
    normal={}
    counts=Counter()
    def visit(s,last,d):
        counts[d]+=1
        key=s[24:]
        if key in normal: assert normal[key]==s[:24], 'short corner-only collision'
        else: normal[key]=s[:24]
        if d<4:
            for m,p in enumerate(moves):
                if last==16 or allow[16*last+m]:visit(step(s,p),m,d+1)
    visit(solved,16,0)
    assert sum(counts.values())==37665
    # Independently check that the normalized half inventory represents
    # every literal half action. This also checks the split at shorter depths.
    full={k+v for v,k in normal.items()}
    literal=0
    def raw(s,d):
        nonlocal literal
        literal+=1
        assert s in full
        if d<4:
            for p in moves:raw(step(s,p),d+1)
    raw(solved,0)
    assert literal==69905
    for r in rotations:
        for m,p in enumerate(moves):
            z=rename(r,[m])[0]
            assert step(r,moves[z])==step(p,r)
    # If t=a inverse(b) fixes edges and centres visibly, solved.a and
    # solved.b agree on those sites. The collision check forces equality
    # on corners as well. Thus no nonidentity visible corner-only t costs ≤8.
    v=[1]*16;words=[1,16]
    for d in range(2,15):
        v=[sum(v[i] for i in range(16) if allow[16*i+j]) for j in range(16)]
        words.append(sum(v))
    population=11520*239500800*369600**2
    rows={}
    for budget in (21,22):
        cap=12*11519*sum(words[:budget-8])
        rows[budget]=dict(all_corner_residuals_upper=cap,
            one_turn_lift_upper=17*cap,fraction_after_lift=17*cap/population)
    assert rows[22]['all_corner_residuals_upper']==52526888434212083316
    # The shared-opening bank is a separate family; grant its full upper
    # bound without subtracting any overlap with the unrestricted corners.
    from global_checker_parallel_piece_loops import read_bank
    eb,cb,_=read_bank()
    eh=Counter(len(w) for _,w in eb);ch=Counter(len(w) for _,w in cb)
    shared22=24*sum(words[u]*words[g]*x*y for u in range(15) for g in range(8)
        for a,x in eh.items() for b,y in ch.items() if 0<a+b and u+2*g+a+b<=22)
    assert shared22==6134617079769734112
    broad22=shared22+rows[22]['all_corner_residuals_upper']
    assert 10000*17*broad22 < 27*population
    print(json.dumps(dict(scope='Arbitrary nontrivial corner-only visible residual after '
        'a charged arbitrary prefix; all solved frames. Native projection census.',
        normalized_halves_by_depth=dict(sorted(counts.items())),
        distinct_projected_keys=len(normal),literal_halves=literal,
        minimum_nontrivial_corner_cost=9,legal_population=population,bounds=rows,
        shared_bank22_upper=shared22,combined22_upper=broad22,
        combined_one_turn_lift_upper=17*broad22,
        combined_lift_fraction_upper=17*broad22/population),indent=2))

if __name__=='__main__':main()
