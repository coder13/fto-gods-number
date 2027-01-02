"""Price-cap template capacity as the number of free trits increases."""
from hashlib import sha256
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent

def main():
    source=ROOT/'results/global-checker-free-pair-capacity.json'
    data=json.loads(source.read_text())
    a=data['fixed_trit_cumulative']; b=data['free_trit_cumulative']
    n=data['slice_population']; hard=data['minimum_hard_region']
    edge_mass=369600*11520
    # Relax adjacency and all center constraints. The number of choices
    # factors by run, with a[d] for fixed trits and b[d] for free trits.
    dp={(0,0):1}; rows=[]
    for k in range(1,22):
        nxt={}
        for (cost,free),v in dp.items():
            for d in range(1,min(len(a)-1,21-cost)+1):
                for f,w in ((free,a[d]),(free+1,b[d])):
                    key=cost+d,f
                    nxt[key]=max(nxt.get(key,0),v*w)
        dp=nxt
        if k<8:continue
        for f in range(k+1):
            raw=max((v for (cost,free),v in dp.items() if free==f),default=0)
            if not raw:continue
            # At most 81**f edge actions; fixed edge leaves at most
            # 369600 opposite palettes and 11520 corner configurations.
            bound=min(raw,81**f*edge_mass)
            rows.append(dict(runs=k,free_trits=f,raw_upper=raw,states_upper=bound))
    by_free=[]
    for f in range(22):
        rr=[r for r in rows if r['free_trits']==f]
        if not rr:continue
        m=max(r['states_upper'] for r in rr)
        by_free.append(dict(free_trits=f,states_upper=m,
            necessary_templates_hard=(hard+m-1)//m,
            necessary_templates_full_minus_one=(n-1+m-1)//m))
    out=dict(source_sha256=sha256(source.read_bytes()).hexdigest(),
             scope='Fixed frame, initial board, run caps totaling at most 21, '
                   'and all but f trits fixed. Free positions may be anywhere. '
                   'One designated-side palette transport to the target. '
                   'At least eight runs. Bounds ignore center matching and '
                   'relax adjacency. No new solved states.',
             rows=rows,by_free=by_free)
    (ROOT/'results/global-checker-free-trit-capacity.json').write_text(
        json.dumps(out,indent=2)+'\n')
    for r in by_free[:10]:print(r)

if __name__=='__main__':main()
