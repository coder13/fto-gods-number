"""Exact priced union across two different fixed seams in one output bucket.

Bucket by physical edge and right-core palette orbit. Enumerate only the
11,520 possible left palettes per sheet; use bitsets for right-core prices.
This is a bounded pilot, not an enumeration of all full states.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from functools import lru_cache
from time import monotonic
import json
from global_checker_disjoint_sheets import prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import solved,step,play,undo,moves
from extend23 import check

SEAMS=((),(3,0))

@dataclass
class Sheet:
    x:bytes
    w:tuple
    i:int
    seam:int
    tb:bytes
    u:bytes

def main():
    start=monotonic()
    assert SEAMS[1][0] in B and SEAMS[1][1] in A
    assert step(moves[3],moves[0])!=step(moves[0],moves[3])
    a,b=End(A),End(B)
    ts=[Transport(e,S[s]) for s,e in enumerate((a,b))]
    lc=[p[:24] for p in a.core];rc=[p[:24] for p in b.core]
    li={p:i for i,p in enumerate(lc)};ri={p:i for i,p in enumerate(rc)}
    assert set(li)==set(ri) and len(li)==11520
    invs={p:inv(p) for p in lc}
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    seamperm=[play(bytes(range(60)),w) for w in SEAMS]
    seam_r=[proj(p,S[0]) for p in seamperm]
    groups=defaultdict(list);reject=Counter()
    for x,w in prefixes(3):
      for i in range(3):
       for sn,seam in enumerate(SEAMS):
        xb=play(step(x,a.trit[i]),seam)
        ra,ta=ts[0].which[enc(x,0)]
        rb,tb=ts[1].which[enc(xb,1)]
        if len(ts[0].stab[ra])!=1 or len(ts[1].stab[rb])!=1:
            reject['nonfree']+=1;continue
        groups[xb[24:36],rb].append(Sheet(x,w,i,sn,tb,seamperm[sn][:24]))
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets=[bytes(colors[0].index(v) for v in bytes.fromhex(o['representative']))
             for row in plan['rows'] for o in row['color_orbits']]
    def eligible(key,rows):
        return len({sh.seam for sh in rows})==2
    mixed=[(key,rows) for key,rows in groups.items() if eligible(key,rows)]
    setup=monotonic()-start
    if not mixed:
        return dict(buckets=len(groups),mixed_buckets=0,rejected=reject,
                    setup_seconds=round(setup,3),scope='No mixed bucket in this panel.')
    # Prefer a mixed bucket that can reach a named palette, then maximize
    # the smaller seam population, then total sheets, then the key.
    def hits(sh,pal):
        oid,_=ts[0].which[action(pal,inv(seam_r[sh.seam]))]
        return oid==ts[0].which[enc(sh.x,0)][0]
    def score(item):
        key,rows=item
        h=sum(any(hits(sh,p) for sh in rows) for p in targets)
        ns=Counter(sh.seam for sh in rows)
        return bool(h),min(ns.values()),len(rows),key
    # Restrict scoring to the largest mixed buckets to keep the pilot light.
    shortlist=sorted(mixed,key=lambda item:(len(item[1]),item[0]),reverse=True)[:32]
    key,rows=max(shortlist,key=score)
    @lru_cache(maxsize=None)
    def bmasks(tb):
        t=ts[1].index[tb]
        raw=[bytearray((11520+7)//8) for _ in range(12)]
        for ix,bc in enumerate(rc):
            d=ri[mul(invs[rc[t]],bc)]
            cost=b.depth[81*d]
            raw[cost][ix//8]|=1<<(ix%8)
        out=[];cur=0
        for v in raw:
            cur|=int.from_bytes(v,'little');out.append(cur)
        return out
    def entries(sh,D):
        # Every c produces a different physical R palette. B is a
        # normalized right-core corner action shared by all sheets.
        ta=ts[0].which[enc(sh.x,0)][1]
        p=mul(corner[sh.x[:24]],invs[lc[ts[0].index[ta]]])
        q=mul(sh.u,invs[rc[ts[1].index[sh.tb]]])
        base=enc(sh.x,0)
        for c,ac in enumerate(lc):
            pal=action(action(base,ts[0].core[c]),seam_r[sh.seam])
            remain=D-len(sh.w)-len(SEAMS[sh.seam])-a.depth[81*c+sh.i]
            if remain<0:continue
            # Corner offset is P A Q with A=ta*c.
            off=mul(mul(p,mul(lc[ts[0].index[ta]],ac)),q)
            yield pal,off,bmasks(sh.tb)[min(11,remain)]
    def union(sub,D,only=None):
        by={}
        for sh in sub:
          for pal,off,mask in entries(sh,D):
            if only is not None and pal!=only:continue
            k=pal,off
            by[k]=by.get(k,0)|mask
        return sum(v.bit_count() for v in by.values())
    totals={};byseam={};slices={}
    for D in (21,23):
        totals[str(D)]=union(rows,D)
        byseam[str(D)]=[union([sh for sh in rows if sh.seam==sn],D) for sn in range(2)]
    for sid,pal in enumerate(targets):
        if any(hits(sh,pal) for sh in rows):
            slices[str(sid)]={str(D):union(rows,D,pal) for D in (21,23)}
    # Independent literal subrectangle: use common physical R palette and
    # normalized B coordinates, but replay original words on all sites.
    literal={D:set() for D in (21,23)};compressed={D:0 for D in (21,23)}
    bbits=sum(1<<ri[p] for p in rc[:2])
    for D in (21,23):
        offsets={}
        for sh in rows:
          ta=ts[0].which[enc(sh.x,0)][1]
          for c in range(2):
           for d in range(2):
            word=list(sh.w)+a.path(81*c+sh.i)+list(SEAMS[sh.seam])+b.path(81*d)
            if len(word)>D:continue
            x=play(solved,word);literal[D].add(x)
            pal=action(action(enc(sh.x,0),ts[0].core[c]),seam_r[sh.seam])
            bc=mul(rc[ts[1].index[sh.tb]],rc[d])
            p=mul(corner[sh.x[:24]],invs[lc[ts[0].index[ta]]])
            q=mul(sh.u,invs[rc[ts[1].index[sh.tb]]])
            off=mul(mul(p,mul(lc[ts[0].index[ta]],lc[c])),q)
            assert step(solved[:24],mul(off,bc))==x[:24]
            rb,bt=ts[1].which[enc(x,1)]
            assert rb==key[1] and bt==mul(sh.tb,ts[1].core[d])
            assert x[24:36]==key[0] and enc(x,0)==pal
            k=x[24:36],pal,off
            offsets[k]=offsets.get(k,0)|(1<<ri[bc])
        compressed[D]=sum(v.bit_count() for v in offsets.values())
        assert compressed[D]==len(literal[D])
    dual=0
    for sh in rows:
        word=list(sh.w)+a.path(81*37+sh.i)+list(SEAMS[sh.seam])+b.path(81*91)
        if len(word)<=23 and dual<16:
            check(play(solved,word),undo(word),23);dual+=1
    return dict(buckets=len(groups),mixed_buckets=len(mixed),rejected=reject,
        selected_bucket=dict(edge=key[0].hex(),right_palette_orbit=key[1],
                             sheets=len(rows),by_seam=Counter(sh.seam for sh in rows)),
        distinct=totals,individual_seam_counts=byseam,
        overlap={D:sum(byseam[D])-totals[D] for D in totals},
        named_slice_counts=slices,literal_sample={str(D):len(v) for D,v in literal.items()},
        dual_replays=dual,setup_seconds=round(setup,3),
        total_seconds=round(monotonic()-start,3),
        scope='One selected mixed bucket only. Two fixed seams, one frame/order, '
              'free palettes and charged prefixes/core actions. Other buckets and '
              'historical overlap are not counted.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
