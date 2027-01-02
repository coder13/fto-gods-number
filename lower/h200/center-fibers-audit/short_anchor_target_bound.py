"""Use each named target's stabilizer to bound two checkerboard ends."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from global_checker_interleaved_fiber import act,inv,mul,proj
from global_checker_route import A,B,factor
from global_checker_guard_slice_seeds import S
from model import identity,play


def main():
    start=time.monotonic()
    manifest=json.loads((Path(__file__).resolve().parents[1]/
        'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in manifest['rows'] for o in r['color_orbits']]
    assert len(reps)==24
    results=[]
    for side,(active,passive) in enumerate(((A,B),(B,A))):
        sites=S[side];other=S[1-side]
        def groups(faces):
            support=set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
            core,_=factor([m for f in faces for m in (f,f+8)],set(identity)-support)
            trit,_=factor([m for f in faces for m in (f,f+8)],support)
            assert len(core)==11520 and len(trit)==81
            return core,trit
        ac,at=groups(active);pc,pt=groups(passive)
        assert all(p[i]==i for p in pc for i in sites)
        cp=[proj(p,sites) for p in ac]
        tp=[proj(p,sites) for p in at]
        pp=[proj(p,sites) for p in pt]
        assert all(mul(c,t)==mul(t,c) for c in cp for t in tp)
        masks={t:0 for t in combinations(range(12),3)}
        for j,p in enumerate(cp):
            bit=1<<j
            for t in masks:
                if all(p[i] in t for i in t):masks[t]|=bit
        def stab(z):
            blocks=sorted(tuple(i for i,c in enumerate(z) if c==v) for v in set(z))
            assert len(blocks)==4 and all(len(b)==3 for b in blocks)
            bits=(1<<11520)-1
            for block in blocks:bits &= masks[block]
            return bits.bit_count()
        mids=[bytes(range(12))]
        for p in (m for f in passive for m in (f,f+8)):
            for q in (m for f in active for m in (f,f+8)):
                mids.append(proj(play(bytes(range(60)),(p,q)),sites))
        assert len(mids)==65
        for rid,(s,z) in enumerate(reps):
            if s!=side:continue
            # Active first: remove passive trit and middle from the target.
            # The active trit commutes with its core, so removing it does
            # not change the stabilizer. Passive core fixes this side.
            first=sum(stab(act(act(z,inv(t)),inv(u))) for u in mids for t in pp)
            # Active last: its trit commutes with its core. All earlier
            # factors are fixed when counting possible active cores.
            last=65*81*stab(z)
            # 81 active trits and 11520 passive cores remain free.
            factor_count=81*11520*(first+last)
            rows=[]
            for k in range(7):
                n=12*sum(16**j for j in range(k+1))*factor_count
                rows.append(dict(max_prefix=k,upper=str(n),
                                 ratio=n/(369600*11520*239500800)))
            results.append(dict(slice=rid,side=side,target_stabilizer=stab(z),
                                first_sum=first,last_sum=last,bounds=rows))
    print(json.dumps(dict(slices=sorted(results,key=lambda r:r['slice']),
                          seconds=round(time.monotonic()-start,3),
                          scope='Per named slice upper bound, ignoring costs and collisions. '
                          'Conditional on the native group factorization and legal product.'),indent=2))


if __name__=='__main__':main()
