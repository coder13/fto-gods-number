"""Bounded planted tests of fixed-trit, free-palette stripe generation."""
import json,random,hashlib
from collections import Counter
from pathlib import Path
from time import monotonic
from global_checker_multirun_join import Join
from global_checker_multirun_stripe import stripe,physical_state
from extend23 import check,rename
from model import solved,play,step,rotations,undo
ROOT=Path(__file__).resolve().parent

def main():
    start=monotonic();j=Join();setup=monotonic()-start
    rng=random.Random(922711);rows=[];receipts=[]
    for n in (9,11):
      for first in (0,1):
        sides=tuple((first+i)%2 for i in range(n))
        chosen=[rng.choice([x for x,d in enumerate(j.ends[s].depth) if d in (1,2)])
                for s in sides]
        ts=tuple(x%81 for x in chosen);cs=tuple(x//81 for x in chosen)
        w=j.witness(sides,ts,cs,0);frame=(3*n+first)%12
        target=step(play(solved,w),rotations[frame])
        for cap in (2,3,4):
            t=monotonic()
            out,stats=stripe(j,target,sides,ts,frame,23,cap,100000,10000)
            # Every output has an exact physical word, even if the scan stops.
            for (palette,corner),(cost,cores) in out.items():
                state=physical_state(j,target,frame,palette,corner)
                word=j.witness(sides,ts,cores,0)
                assert len(word)==cost and step(play(solved,word),rotations[frame])==state
            samples=sorted(out.items(),key=lambda z:z[0])[:16]
            for (palette,corner),(cost,cores) in samples:
                state=physical_state(j,target,frame,palette,corner)
                word=j.witness(sides,ts,cores,0)
                solution=rename(rotations[frame],undo(word))
                check(state,solution,23)
                receipts.append(f'{n}\t{first}\t{cap}\t{frame}\t{cost}\t'
                    +state.hex()+'\t'+''.join(format(m,'x') for m in solution)+'\n')
            groups=Counter(p for p,c in out)
            # Cross-check all recovered keys against the fixed-body recognizer.
            # Re-query at most two palettes, preserving the original frame.
            for palette in sorted(groups)[:2]:
                exemplar=next(c for p,c in out if p==palette)
                state=physical_state(j,target,frame,palette,exemplar)
                direct,ds=j.solve(state,sides,ts,frame,23,cap,100000)
                if ds['complete']:
                    expect={c:d for (p,c),(d,_) in out.items() if p==palette}
                    got={c:d for c,(d,_) in direct.items()}
                    assert all(got.get(c,255)<=d for c,d in expect.items())
                    if stats['complete']:assert got==expect
            # Independent cost-only bound before imposing the center equation.
            from global_checker_multirun_stripe_bound import multiply
            h=Counter({0:1})
            for side,trit in zip(sides,ts):
                price=Counter(d for d,c in j.options[side][trit] if d<=cap)
                h=multiply(h,price,23)
            if 'priced_tuple_upper' in stats:
                assert stats['priced_tuple_upper']<=sum(h.values())
            digest=hashlib.sha256()
            for (palette,corner),(cost,_) in sorted(out.items()):
                digest.update(palette+corner+bytes([cost]))
            rows.append(dict(runs=n,first=first,run_cap=cap,frame=frame,
                target=target.hex(),trits=ts,unconstrained_tuple_upper=sum(h.values()),
                output_sha256=digest.hexdigest(),
                distinct_states=len(out),palettes=len(groups),
                complete_palettes=sum(v==11520 for v in groups.values()),
                replayed_all=len(out),dual_replayed=len(samples),stats=stats,
                seconds=round(monotonic()-t,3)))
    raw=''.join(receipts).encode()
    (ROOT/'results/global-checker-multirun-stripe-receipts.tsv').write_bytes(raw)
    return dict(setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        seed=922711,rows=rows,receipt_sha256=hashlib.sha256(raw).hexdigest(),
        scope='Planted fixed-trit, fixed-edge and fixed-side-0-palette stripes. '
              'Native full-state replay for all outputs; dual replay of up to 16 per row. '
              'Incomplete rows are sound subsets only. No global or held-out claim.')
if __name__=='__main__':
    r=main()
    (ROOT/'results/global-checker-multirun-stripe-control.json').write_text(json.dumps(r,indent=2)+'\n')
    for row in r['rows']:print(row)
