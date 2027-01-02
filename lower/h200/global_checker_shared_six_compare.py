"""Compare frozen shared-six priced ledgers. No search or new certificates."""
import gzip,hashlib,json
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent/'results'

def load(stem,meta):
    h=hashlib.sha256()
    rows={}
    with gzip.open(D/(stem+'.tsv.gz'),'rb') as f:
        for line in f:
            h.update(line)
            qi,ci,d,ti,*cores=map(int,line.split())
            assert 0<=qi<len(meta['queries']) and 0<=ci<11520
            assert len(cores)==6 and d<=23 and ti<len(meta['tuples'])
            assert (qi,ci) not in rows
            rows[qi,ci]=(d,ti,tuple(cores))
    assert h.hexdigest()==meta['ledger_sha256']
    return rows

def main():
    base='global-checker-shared-six'
    a=json.loads((D/(base+'.json')).read_text())
    b=json.loads((D/(base+'-8x32.json')).read_text())
    assert a['edge']==b['edge'] and a['fixed_palette']==b['fixed_palette']
    assert a['queries'][:32]==b['queries'][:32] and a['tuples']==b['tuples'][:2]
    ar=load(base,a);br=load(base+'-8x32',b)
    result={}
    for d in (21,23):
        x={k for k,v in ar.items() if k[0]<32 and v[0]<=d}
        y={k for k,v in br.items() if k[0]<32 and v[0]<=d}
        assert x<=y
        ns=[sum(k[0]==i for k in y) for i in range(32)]
        result[str(d)]=dict(two=len(x),eight=len(y),added=len(y-x),
            lost=len(x-y),cheaper_on_existing=sum(br[k][0]<ar[k][0] for k in x),
            denominator=32*11520,remaining=32*11520-len(y),
            complete=sum(n==11520 for n in ns),min_per_palette=min(ns),
            max_per_palette=max(ns))
    # The first half of each alternating triple is shared across destinations.
    left=Counter((v[1],v[2][0],v[2][2],v[2][4]) for k,v in ar.items()
                 if k[0]<256)
    destinations={}
    for k,v in ar.items():
        if k[0]<256:
            destinations.setdefault((v[1],v[2][0],v[2][2],v[2][4]),set()).add(k[0])
    return dict(paired_32=result, sample256=dict(denominator=256*11520,
        states21=sum(k[0]<256 and v[0]<=21 for k,v in ar.items()),
        states23=sum(k[0]<256 for k in ar),
        remaining23=256*11520-sum(k[0]<256 for k in ar),
        chosen_left_triples=len(left),
        chosen_left_triples_reused_across_palettes=sum(len(s)>1 for s in destinations.values()),
        max_palettes_per_chosen_left_triple=max(map(len,destinations.values()))),
        scope='Counts on frozen sampled palettes only. No global union or completeness claim.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
