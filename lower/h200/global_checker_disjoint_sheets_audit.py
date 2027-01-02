"""Independent finite audit of priced two-core sheet disjointness."""
from collections import Counter,defaultdict
from hashlib import sha256
from time import monotonic
from math import factorial
import gzip,json
from global_checker_adaptive_stripe import palettes,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step,play,undo

def orbit_index(end,sites):
    core=[proj(p,sites) for p in end.core]
    out={}; sizes=[]
    for x in palettes():
        if x in out:continue
        row={}
        for i,p in enumerate(core):
            y=action(x,p)
            if y not in row:row[y]=i
        size=len(row)
        assert 11520%size==0
        oid=len(sizes);sizes.append(size)
        for y,i in row.items():
            assert y not in out
            out[y]=(oid,i,size)
    assert len(out)==369600
    return out,sizes

def main():
    start=monotonic()
    a,b=End(A),End(B)
    maps=[orbit_index(end,S[s])[0] for s,end in enumerate((a,b))]
    colors=[sorted({solved[h] for h in s}) for s in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    lc=[p[:24] for p in a.core];rc=[p[:24] for p in b.core]
    assert len(set(lc))==11520 and set(lc)==set(rc)
    inverses={p:inv(p) for p in lc}
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    meta=json.loads((ROOT/'results/global-checker-disjoint-sheets.json').read_text())
    raw=gzip.open(ROOT/'results/global-checker-disjoint-sheets.tsv.gz','rb').read()
    assert sha256(raw).hexdigest()==meta['ledger_sha256']
    buckets=defaultdict(list); sheets=[]
    comparisons=0
    for line in raw.decode().splitlines():
        hx,w=line.split('\t');x=bytes.fromhex(hx);word=[int(c,16) for c in w]
        assert play(solved,word)==x
        ia,ca,sa=maps[0][enc(x,0)]
        ib,cb,sb=maps[1][enc(x,1)]
        assert sa==sb==11520
        p=mul(corner[x[:24]],inverses[lc[ca]])
        q=inverses[rc[cb]]
        key=x[24:36],ia,ib
        for op,oq in buckets[key]:
            u=mul(inverses[op],p);v=mul(oq,inverses[q])
            # Direct search for a conjugator, independent of the class table.
            assert not any(mul(mul(inverses[g],u),g)==v for g in lc)
            comparisons+=1
        buckets[key].append((p,q));sheets.append((x,word))
    assert len(sheets)==meta['accepted']
    hist=Counter()
    ha=Counter(a.depth[81*c] for c in range(11520))
    hb=Counter(b.depth[81*d] for d in range(11520))
    for da,na in ha.items():
      for db,nb in hb.items():hist[da+db]+=na*nb
    counts={str(budget):sum(sum(n for d,n in hist.items() if d+len(w)<=budget)
                              for x,w in sheets) for budget in (21,23)}
    assert counts==meta['certified_distinct']
    # Compare small literal sub-sheets against one global set of states.
    sample=set()
    for x,w in sheets:
      for c,d in ((0,0),(0,1),(1,0),(37,91)):
        z=step(step(x,a.core[c]),b.core[d])
        assert z not in sample
        sample.add(z)
    return dict(sheets=len(sheets),same_bucket_nonconjugacy_checks=comparisons,
                literal_distinct_sample=len(sample),certified_distinct=counts,
                seconds=round(monotonic()-start,3),
                scope='Independent orbit enumeration and conjugator search; '
                      'literal sample checks disjointness. No historical union.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
