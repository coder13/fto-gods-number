"""Independent physical ledger audit for the five-run selected bodies."""
from collections import Counter
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step,play,moves,rotations

def main():
    start=monotonic()
    a=End(A)
    corners=sorted(step(solved,p)[:24] for p in a.core)
    meta=json.loads((ROOT/'results/global-checker-five-run-join.json').read_text())
    bound=json.loads((ROOT/'results/global-checker-five-run-preflight.json').read_text())
    results=[]
    for row,pre in zip(meta['bodies'],bound['bodies']):
        assert row['slice']==pre['slice']
        body=bytes.fromhex(row['body'])
        raw=gzip.open(ROOT/f"results/global-checker-five-run-s{row['slice']}.tsv.gz",'rb').read()
        assert sha256(raw).hexdigest()==row['ledger_sha256']
        lines=[s.split('\t') for s in raw.decode().splitlines()]
        assert len(lines)==len(corners)==11520
        hist=Counter()
        for ix,line in enumerate(lines):
            assert int(line[0])==ix
            if line[1]=='-':continue
            cost=int(line[1]); word=[int(c,16) for c in line[4]]
            assert len(word)==cost<=23
            check(corners[ix]+body,word,23)
            hist[cost]+=1
        assert dict(hist)=={int(k):v for k,v in row['cost_histogram'].items()}
        assert sum(hist.values())==row['covered23']
        assert sum(v for k,v in hist.items() if k<=21)==row['covered21']
        for budget in (21,23):
            n=row['covered'+str(budget)]
            upper=sum(o['counts']['representation_upper_'+str(budget)] for o in pre['orders'])
            assert n<=upper
        results.append(dict(slice=row['slice'],replayed=sum(hist.values()),
                            covered21=row['covered21']))
    # Independent full-state BFS validates the join's union and prices on
    # a shallow planted stripe. Every word of length <=4 is in this grammar.
    from global_checker_five_run_join import Transport,join
    from global_checker_five_run_preflight import edge_index
    b=End(B)
    transports=[Transport(end,S[side]) for side,end in enumerate((a,b))]
    ids={c:i for i,c in enumerate(corners)}
    planted=step(play(solved,[0,3,1,4]),rotations[3])
    frontier={solved};dist={solved:0}
    for depth in range(1,5):
        nxt={step(x,m) for x in frontier for m in moves}-dist.keys()
        dist.update((x,depth) for x in nxt)
        frontier=nxt
    expected={}
    for x,d in dist.items():
      for r in rotations:
        y=step(x,r)
        if y[24:]==planted[24:]:
            ix=ids[y[:24]]
            expected[ix]=min(expected.get(ix,255),d)
    got={}
    for side,(left,right) in enumerate(((a,b),(b,a))):
        index=edge_index(left,right)
        found,_=join(planted,left,right,side,index,transports,4,ids)
        for ix,(d,_) in found.items():got[ix]=min(got.get(ix,255),d)
        del index
    assert got==expected and got
    return dict(bodies=results,shallow_control=dict(states=len(dist),corners=len(got),depth=4),
                seconds=round(monotonic()-start,3),
                scope='Independent native and sticker replay of retained words. '
                      'This does not independently prove completeness of the join.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
