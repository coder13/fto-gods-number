"""Exact compressed union for a fixed right trit, variable left trit.

A sheet is a prefix followed by a left action, a fixed paid seam,
and a right action.
Within a bucket of equal output edge and free palette orbits, normalized
palette coordinates A,B range independently over the common core group.
The corner is P A Q B, with the seam folded into Q. At fixed A, equal P A Q means equal corners for
each B. Union affordable B values as bitsets, retaining a witness per sheet.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from time import monotonic
from hashlib import sha256
import gzip,json
from global_checker_disjoint_sheets import prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import solved,step,play,undo,moves
from extend23 import check

SEAM=(3,0)  # B then A, both charged

@dataclass
class Sheet:
    x:bytes
    w:tuple
    i:int
    ta:bytes
    tb:bytes
    p:bytes
    q:bytes

def prepare():
    assert SEAM[0] in B and SEAM[1] in A
    assert step(moves[SEAM[0]],moves[SEAM[1]])!=step(moves[SEAM[1]],moves[SEAM[0]])
    a,b=End(A),End(B)
    ts=[Transport(e,S[s]) for s,e in enumerate((a,b))]
    lc=[p[:24] for p in a.core];rc=[p[:24] for p in b.core]
    assert set(lc)==set(rc) and len(set(lc))==11520
    invs={p:inv(p) for p in lc}
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    seam_corner=play(bytes(range(60)),SEAM)[:24]
    groups=defaultdict(list);reject=Counter()
    for x,w in prefixes(3):
      for i in range(3):
        ra,ta=ts[0].which[enc(x,0)]
        xb=play(step(x,a.trit[i]),SEAM)
        rb,tb=ts[1].which[enc(xb,1)]
        if len(ts[0].stab[ra])!=1 or len(ts[1].stab[rb])!=1:
            reject['nonfree']+=1;continue
        # right trit is zero throughout
        key=(xb[24:36],ra,rb)
        p=mul(corner[x[:24]],invs[lc[ts[0].index[ta]]])
        q=mul(seam_corner,invs[rc[ts[1].index[tb]]])
        groups[key].append(Sheet(x,w,i,ta,tb,p,q))
    return a,b,ts,lc,rc,invs,groups,reject,colors

def main():
    from functools import lru_cache
    start=monotonic()
    a,b,ts,lc,rc,invs,groups,reject,colors=prepare()
    setup=monotonic()-start
    li={p:i for i,p in enumerate(lc)}
    ri={p:i for i,p in enumerate(rc)}
    # The common corner permutation group identifies both core groups.
    lci=[invs[p] for p in lc]
    @lru_cache(maxsize=None)
    def bprices(tb):
        t=ts[1].index[tb]
        return [b.depth[81*ri[mul(invs[rc[t]],p)]] for p in rc]
    @lru_cache(maxsize=None)
    def bmasks(tb):
        prices=bprices(tb)
        raw=[bytearray((len(rc)+7)//8) for _ in range(12)]
        for ix,d in enumerate(prices):raw[d][ix//8]|=1<<(ix%8)
        masks=[];cur=0
        for v in raw:
            cur|=int.from_bytes(v,'little');masks.append(cur)
        return masks
    def mask(sh,acorner,budget):
        c=li[mul(lci[ts[0].index[sh.ta]],acorner)]
        remain=budget-len(sh.w)-len(SEAM)-a.depth[81*c+sh.i]
        if remain<0:return 0
        return bmasks(sh.tb)[min(11,remain)]
    def union_at(rows,acorner,budget):
        bycorner={}
        for sh in rows:
            bits=mask(sh,acorner,budget)
            if not bits:continue
            off=mul(mul(sh.p,acorner),sh.q)
            bycorner[off]=bycorner.get(off,0)|bits
        return sum(v.bit_count() for v in bycorner.values())
    # Bounded pilot: select the largest bucket touching a named S0
    # slice. Ties are resolved by the complete bucket key.
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    seam=proj(play(bytes(range(60)),SEAM),S[0])
    targets=[action(bytes(colors[0].index(v) for v in bytes.fromhex(o['representative'])),inv(seam))
             for row in plan['rows'] for o in row['color_orbits']]
    target_ids=[ts[0].which[p][0] for p in targets]
    eligible=[(key,rows) for key,rows in groups.items() if key[1] in target_ids]
    key,rows=max(eligible,key=lambda item:(len(item[1]),item[0]))
    totals={};best_single={};naive={}
    for budget in (21,23):
        totals[str(budget)]=sum(union_at(rows,ac,budget) for ac in lc)
        single=[]
        for sh in rows:
            ha=Counter(a.depth[81*c+sh.i] for c in range(11520))
            hb=Counter(b.depth[81*d] for d in range(11520))
            single.append(sum(n*m for d,n in ha.items() for e,m in hb.items()
                              if len(sh.w)+len(SEAM)+d+e<=budget))
        best_single[str(budget)]=max(single)
        naive[str(budget)]=sum(single)
    slice_counts={}
    for sid,pal in enumerate(targets):
        oid,t=ts[0].which[pal]
        if oid!=key[1]:continue
        ac=lc[ts[0].index[t]]
        slice_counts[str(sid)]={str(D):union_at(rows,ac,D) for D in (21,23)}
    # Compare literal full states with the compressed union for a small
    # rectangle in normalized coordinates, at both charged budgets.
    sample_a=lc[:4];sample_b=rc[:4]
    bbits=sum(1<<ri[p] for p in sample_b)
    literal={D:set() for D in (21,23)}
    compressed={D:0 for D in (21,23)}
    dual=0
    for ac in sample_a:
      for D in (21,23):
        corners={}
        for sh in rows:
            bits=mask(sh,ac,D)&bbits
            if bits:
                off=mul(mul(sh.p,ac),sh.q)
                corners[off]=corners.get(off,0)|bits
        compressed[D]+=sum(v.bit_count() for v in corners.values())
      for bc in sample_b:
       for sh in rows:
        c=li[mul(lci[ts[0].index[sh.ta]],ac)]
        d=ri[mul(invs[rc[ts[1].index[sh.tb]]],bc)]
        word=list(sh.w)+a.path(81*c+sh.i)+list(SEAM)+b.path(81*d)
        if len(word)>23:continue
        x=play(solved,word)
        for D in (21,23):
            if len(word)<=D:literal[D].add(x)
        if dual<16:check(x,undo(word),23);dual+=1
    assert compressed=={D:len(v) for D,v in literal.items()}
    return dict(buckets=len(groups),sheets=sum(map(len,groups.values())),
        bucket_sizes=dict(sorted(Counter(map(len,groups.values())).items())),
        selected_bucket=dict(edge=key[0].hex(),ra=key[1],rb=key[2],
                             sheets=len(rows),
                             named_slices=[i for i,v in enumerate(target_ids) if v==key[1]]),
        seam=SEAM,distinct=totals,best_single=best_single,naive=naive,
        marginal_over_best_single={k:totals[k]-best_single[k] for k in totals},
        duplicate_tuple_excess={k:naive[k]-totals[k] for k in totals},
        named_slice_counts=slice_counts,
        literal_sample={str(D):len(v) for D,v in literal.items()},dual_replays=dual,
        setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        scope='Exact union in one deterministically selected bucket. Fixed '
              'right trit zero, three left trits, prefixes through three, '
              'and one fixed paid B-A seam. Other buckets are not counted; '
              'no historical novelty claim.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
