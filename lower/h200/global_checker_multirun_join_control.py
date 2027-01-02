"""Bounded planted controls for arbitrary-run center-factor recognition."""
import json,random,hashlib
from collections import Counter
from pathlib import Path
from time import monotonic
from global_checker_multirun_join import Join
from extend23 import check,rename
from model import solved,rotations,play,step,undo
from global_checker_interleaved_fiber import inv
ROOT=Path(__file__).resolve().parent

def main():
    start=monotonic();j=Join();setup=monotonic()-start;out=[]
    receipts=[]
    rng=random.Random(922711)
    for n in (9,11):
        for first in (0,1):
            sides=tuple((first+i)%2 for i in range(n))
            chosen=[]
            for s in sides:
                candidates=[x for x,d in enumerate(j.ends[s].depth) if d in (1,2)]
                chosen.append(rng.choice(candidates))
            trits=tuple(x%81 for x in chosen)
            cores=tuple(x//81 for x in chosen)
            w=j.witness(sides,trits,cores,0)
            frame=(3*n+first)%12
            target=step(play(solved,w),rotations[frame])
            for cap in (3,4,5):
                t=monotonic()
                best,stats=j.solve(target,sides,trits,frame,23,run_cap=cap,work_cap=100000)
                seconds=monotonic()-t
                if stats['complete']:
                    assert stats['edge_match']
                    assert target[:24] in best and best[target[:24]][0]<=len(w)
                for corner,(cost,cs) in best.items():
                    word=j.witness(sides,trits,cs,frame)
                    state=corner+target[24:]
                    assert len(word)==cost and step(play(solved,word),rotations[frame])==state
                    solution=rename(rotations[frame],undo(word))
                    check(state,solution,23)
                    receipts.append(f"{n}\t{first}\t{cap}\t{frame}\t{cost}\t"
                        +state.hex()+"\t"+''.join(format(m,'x') for m in solution)
                        +"\t"+','.join(map(str,trits))+"\t"
                        +','.join(map(str,cs))+"\n")
                if cap==3:
                    # Compare all priced center rows to a different algorithm:
                    # one-sided enumeration plus the complete transporter.
                    y=step(target,inv(rotations[frame]))
                    for side in range(2):
                        args=(side,sides,trits,j.encode(y,side),23,cap)
                        a=j.side_rows(*args,Counter(),100000)
                        b=j.side_rows_mitm(*args,Counter(),100000)
                        assert a==b
                out.append(dict(runs=n,first=first,frame=frame,planted_cost=len(w),
                    run_cap=cap,distinct_corners=len(best),
                    corners21=sum(d<=21 for d,c in best.values()),
                    replayed=len(best),stats=stats,seconds=round(seconds,3)))
    raw=''.join(receipts).encode()
    (ROOT/'results/global-checker-multirun-join-receipts.tsv').write_bytes(raw)
    return dict(receipts_sha256=hashlib.sha256(raw).hexdigest(),receipt_rows=len(receipts),
        setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        seed=922711,controls=out,scope='Exact only when complete=true, for each '
        'specified frame and trit tuple, run-price cap and total <=23. Planted '
        'controls only. Capped searches are incomplete.')
if __name__=='__main__':
    res=main()
    (ROOT/'results/global-checker-multirun-join-control.json').write_text(json.dumps(res,indent=2)+'\n')
    print(json.dumps(res,indent=2))
