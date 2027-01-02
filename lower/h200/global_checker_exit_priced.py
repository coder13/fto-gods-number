"""Fixed-radius variants of the canonical two-exit inventory bound."""
from collections import Counter
from pathlib import Path
import csv,json,sys
from global_checker_route import B,End
from global_checker_cells import HIST
from model import play,identity
from global_checker_exit_floor import ceiling,verify_inputs

def trit_sizes(radii=(7,8)):
    end=End(B)
    index={g[24:36]:i for i,g in enumerate(end.trit)}
    lookup=[]
    for trit in range(81):
        moves=[m for i,m in enumerate(B) for _ in range(trit//3**i%3)]
        lookup.append(index[play(identity,moves)[24:36]])
    assert sorted(lookup)==list(range(81))
    for r in radii:
        sizes=[sum(d<=r for d in end.depth[j::81]) for j in lookup]
        assert sum(sizes)==sum(HIST[:r+1])
        if r==7:assert sizes[71]==3475 and sizes[3]==3440
        yield r,sizes

def exceptions(weights,gaps,counts,whole,cost,eligible):
    # Give every selected token its radius-r contribution, then allow
    # upgrades even from lists outside that selection (a relaxation).
    prices=Counter();extra=Counter()
    for w,bank,allrows in zip(weights,counts.values(),whole.values()):
        for i,n in bank.items():
            if i in eligible:
                prices[i]+=w*n
                extra[i]+=w*(11520*allrows[i]-n)
    target=sum(w*d for w,d in zip(weights,gaps))
    capacity=sorted((p*cost[i][0] for i,p in prices.items()),reverse=True)
    gain=sorted(((p,cost[i][0]) for i,p in extra.items() if p),reverse=True)
    results={}
    for limit in (177,200,225,250,300,400,500,600,700):
        remaining=target-sum(capacity[:limit])
        if remaining<=0:break
        used=0
        for p,n in gain:
            take=min(n,(remaining+p-1)//p)
            used+=take;remaining-=take*p
            if remaining<=0:break
        assert remaining<=0
        results[limit]=used
    return results

def main(root):
    verify_inputs(root)
    base=json.loads(Path(__file__).with_name('global_checker_exit_floor.json').read_text())
    with (root/'priority.csv').open() as f:
        reader=csv.DictReader(f)
        targets=[next(reader) for _ in range(13)]
    ids=[int(r['id']) for r in targets]
    assert ids==base['ids']
    gaps=[int(r['deficit']) for r in targets]
    cost={i:(n,h) for i,n,h in (map(int,l.split()) for l in (root/'all.txt').open())}
    eligible={i for i,(n,h) in cost.items() if n<=32000000 and h<=2}
    out={}
    for radius,sizes in trit_sizes():
        counts={i:Counter() for i in ids}
        whole={i:Counter() for i in ids}
        with (root/'back.csv').open() as f:
            next(f)
            for row in f:
                fields=row.split(',')
                d,i=int(fields[1]),int(fields[0])
                counts[d][i]+=sizes[int(fields[6])]
                whole[d][i]+=1
        passes={}
        for name,bank in [('eligible',eligible),('all',set(cost))]:
            passes[name]=[ceiling(x['weights'],gaps,counts.values(),cost,bank,1)
                          for x in base['eligible'][:2]]
        upgrades=[exceptions(x['weights'],gaps,counts,whole,cost,eligible)
                  for x in base['eligible'][:2]]
        out[radius]=dict(offers=sizes,checks=passes,upgrade_floors=upgrades)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]))
