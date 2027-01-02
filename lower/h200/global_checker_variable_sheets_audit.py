"""Independent finite audit of the variable-trit sheet ledger."""
from collections import Counter,defaultdict
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_disjoint_sheets_audit import orbit_index
from global_checker_adaptive_stripe import action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step,play,undo

def main():
    start=monotonic()
    a,b=End(A),End(B)
    maps=[orbit_index(e,S[s])[0] for s,e in enumerate((a,b))]
    lc=[p[:24] for p in a.core];rc=[p[:24] for p in b.core]
    li={p:i for i,p in enumerate(lc)};ri={p:i for i,p in enumerate(rc)}
    invs={p:inv(p) for p in lc}
    reprs={}
    for x,(oid,t,sz) in maps[0].items():
        if t==bytes(range(12)):reprs[oid]=x
    from functools import lru_cache
    @lru_cache(maxsize=128)
    def palettes(oid,j):
        return frozenset(action(action(reprs[oid],proj(p,S[0])),rt[j]) for p in a.core)
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    lt=[proj(p,S[1]) for p in a.trit]
    rt=[proj(p,S[0]) for p in b.trit]
    lcore=[proj(p,S[0]) for p in a.core]
    rcore=[proj(p,S[1]) for p in b.core]
    raw=gzip.open(ROOT/'results/global-checker-variable-sheets.tsv.gz','rb').read()
    meta=json.loads((ROOT/'results/global-checker-variable-sheets.json').read_text())
    assert sha256(raw).hexdigest()==meta['ledger_sha256']
    buckets=defaultdict(list)
    comparisons=Counter();rows=[]
    for line in raw.decode().splitlines():
        hx,ww,ii,jj=line.split('\t')
        x=bytes.fromhex(hx);w=tuple(int(c,16) for c in ww);i,j=int(ii),int(jj)
        assert play(solved,w)==x
        ra,ta,sa=maps[0][enc(x,0)]
        xb=step(x,a.trit[i])
        rb,tb,sb=maps[1][enc(xb,1)]
        assert sa==sb==11520
        p=mul(corner[x[:24]],invs[lc[ta]])
        q=invs[rc[tb]]
        key=step(xb,b.trit[j])[24:36],rb
        for old in buckets[key]:
            ora,oj,op,oq=old
            if oj==j:
                if ora!=ra:continue
                u=mul(invs[op],p);v=mul(oq,invs[q])
                assert not any(mul(mul(invs[g],u),g)==v for g in lc)
                comparisons['direct_conjugator']+=1
            else:
                # Enumerate physical output palettes, without the producer's
                # orbit-overlap cache or its transporter criterion.
                assert palettes(ora,oj).isdisjoint(palettes(ra,j))
                comparisons['cross_trit_palette_disjoint']+=1
        # Store exact transformed R palette lazily if a later cross-trit
        # comparison needs it.
        buckets[key].append((ra,j,p,q))
        rows.append((x,w,i,j,ra,ta,rb,tb))
    # Cross-trit comparisons were checked separately below.
    return audit_counts(start,rows,comparisons,maps,colors,lt,rt,a,b,meta,raw,enc,check)

def audit_counts(start,rows,comparisons,maps,colors,lt,rt,a,b,meta,raw,enc,check):
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    ha=[Counter(a.depth[81*c+i] for c in range(11520)) for i in range(81)]
    hb=[Counter(b.depth[81*c+i] for c in range(11520)) for i in range(81)]
    ranks=[{proj(p,S[s]):i for i,p in enumerate(e.core)} for s,e in enumerate((a,b))]
    totals={str(D):0 for D in (21,23)}
    slice_counts=[{str(D):0 for D in (21,23)} for _ in meta['named_slices']]
    for x,w,i,j,ra,ta,rb,tb in rows:
        for D in (21,23):
            totals[str(D)]+=sum(n*m for d,n in ha[i].items() for e,m in hb[j].items()
                                if len(w)+d+e<=D)
        for k,sl in enumerate(meta['named_slices']):
            s=sl['side'];pal=bytes(colors[s].index(v) for v in bytes.fromhex(sl['representative']))
            if s==0:
                oid,t,_=maps[0][action(pal,inv(rt[j]))]
                if oid!=ra:continue
                ci=mul(inv(proj(a.core[ta],S[0])),proj(a.core[t],S[0]))
                c=ranks[0][ci]
                fixed=a.depth[81*c+i];other=hb[j]
            else:
                oid,t,_=maps[1][pal]
                if oid!=rb:continue
                di=mul(inv(proj(b.core[tb],S[1])),proj(b.core[t],S[1]))
                d=ranks[1][di]
                fixed=b.depth[81*d+j];other=ha[i]
            for D in (21,23):
                slice_counts[k][str(D)]+=sum(n for cost,n in other.items() if len(w)+fixed+cost<=D)
    assert totals==meta['counts']
    assert slice_counts==[s['counts'] for s in meta['named_slices']]
    for x,w,i,j,*_ in rows[::max(1,len(rows)//32)]:
        c,d=37,91
        word=list(w)+a.path(81*c+i)+b.path(81*d+j)
        if len(word)<=23:check(play(solved,word),undo(word),23)
    return dict(sheets=len(rows),comparisons=comparisons,counts=totals,
                selected_slice_counts_match=True,seconds=round(monotonic()-start,3),
                scope='Independent finite projection and price audit; no historical union.')

def a_core(t,end,sites):
    return proj(end.core[t],sites)
def core_rank(p,end,sites):
    return {proj(q,sites):i for i,q in enumerate(end.core)}[p]

if __name__=='__main__':print(json.dumps(main(),indent=2))
