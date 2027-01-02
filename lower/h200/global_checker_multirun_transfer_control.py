"""Measure exact side-cache reuse on planted, physically matched bodies."""
import json,random
from pathlib import Path
from time import monotonic
from global_checker_multirun_join import Join
from global_checker_guard_slice_seeds import S
from extend23 import check,rename
from model import solved,play,step,rotations,undo
ROOT=Path(__file__).resolve().parent

def main():
    start=monotonic();j=Join();setup=monotonic()-start
    rng=random.Random(401253)
    sides=tuple(i%2 for i in range(9))
    xs=[rng.choice([x for x,d in enumerate(j.ends[s].depth) if d in (1,2)])
        for s in sides]
    trits=tuple(x%81 for x in xs)
    cs=tuple(x//81 for x in xs)
    # All replacements are on board 1, preserving edge and side-0 centers.
    targets=[];seen=set()
    for pos,s in enumerate(sides):
        if s!=1:continue
        for _,c in j.options[s][trits[pos]]:
            if j.ends[s].depth[81*c+trits[pos]]>3:continue
            alt=list(cs);alt[pos]=c
            w=j.witness(sides,trits,alt,0)
            if len(w)>23:continue
            x=play(solved,w);key=bytes(x[i] for i in S[1])
            if key in seen:continue
            if targets:
                assert x[24:36]==targets[0][24:36]
                assert all(x[i]==targets[0][i] for i in S[0])
            seen.add(key);targets.append(x)
            if len(targets)==8:break
        if len(targets)==8:break
    assert len(targets)==8
    results=[];modes=[]
    for use_cache in (False,True):
        cache={} if use_cache else None
        total={};t=monotonic();allbest=[]
        for x in targets:
            best,stats=j.solve(x,sides,trits,0,23,3,100000,cache)
            assert stats['complete']
            for k,v in stats.items():
                if isinstance(v,int) and not isinstance(v,bool):total[k]=total.get(k,0)+v
            allbest.append({c:d for c,(d,_) in best.items()})
            for corner,(cost,cores) in best.items():
                w=j.witness(sides,trits,cores,0)
                assert len(w)==cost and play(solved,w)==corner+x[24:]
                check(corner+x[24:],undo(w),23)
        modes.append(dict(cached=use_cache,seconds=round(monotonic()-t,3),counts=total,
                          distinct_targets=len(targets),corner_outputs=sum(map(len,allbest))))
        results.append(allbest)
    assert results[0]==results[1]
    return dict(seed=401253,setup_seconds=round(setup,3),modes=modes,
                scope='Eight planted targets with common edge and side-0 palette, '
                'fixed frame/trits, run cap 3, total <=23. Exact priced corner '
                'maps agree. Timings include replay; setup separate. No global '
                'or held-out coverage claim.')
if __name__=='__main__':
    r=main()
    (ROOT/'results/global-checker-multirun-transfer-control.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
