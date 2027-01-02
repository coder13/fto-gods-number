"""Priced target-first mixed-route atlas for one edge and one named palette.

For each matching edge/trit tuple and active core, cache the opposite-side
base palette and corner action. Query any opposite palette by transporter;
all compatible full corners and prices follow without repeating the join.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from random import Random
from time import monotonic
import json
from global_checker_disjoint_sheets import prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from global_checker_mixed_sheet_union import SEAMS
from global_checker_adaptive_stripe import palettes
from extend23 import check
from model import solved,step,play,undo

@dataclass
class Entry:
    word:tuple
    base:bytes
    transport:bytes
    orbit:int
    corner:bytes
    j:int
    cost:int

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ta,tb=Transport(a,S[0]),Transport(b,S[1])
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    te=lambda x:bytes(v-24 for v in x[24:36])
    ac=[p[:24] for p in a.core];bc=[p[:24] for p in b.core]
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    ci={p:i for i,p in enumerate(bc)}
    seam=[play(bytes(range(60)),w) for w in SEAMS]
    post={(s,j):mul(proj(u,S[0]),proj(b.trit[j],S[0]))
          for s,u in enumerate(seam) for j in range(81)}
    edgepairs=[]
    for u in seam:
        index=defaultdict(list)
        for i,p in enumerate(a.trit):
          for j,q in enumerate(b.trit):
            index[mul(mul(te(p),te(u)),te(q))].append((i,j))
        edgepairs.append(index)
    edge=bytes.fromhex('201b18231c1d1e1f1a212219')
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    target=bytes(colors[0].index(v) for v in bytes.fromhex(
        [o['representative'] for row in plan['rows'] for o in row['color_orbits']][12]))
    te_edge=bytes(v-24 for v in edge)
    inventory=prefixes(3)
    setup=monotonic()-start
    entries=[];stats=Counter()
    for x,w in inventory:
        oid,tx=ta.which[enc(x,0)]
        rel=mul(inv(te(x)),te_edge)
        for s,u in enumerate(seam):
          for i,j in edgepairs[s].get(rel,()):
            stats['edge_pairs']+=1
            oy,ty=ta.which[action(target,inv(post[s,j]))]
            if oy!=oid:continue
            for h in ta.stab[oid]:
                c=ta.index[mul(mul(inv(tx),h),ty)]
                word=tuple(w)+tuple(a.path(81*c+i))+tuple(SEAMS[s])
                z=play(solved,word)
                # The B core fixes edges and R. Its trit completes them.
                y=step(z,b.trit[j])
                assert y[24:36]==edge and enc(y,0)==target
                oid1,t1=tb.which[enc(z,1)]
                X=mul(mul(corner[x[:24]],ac[c]),u[:24])
                assert step(solved[:24],X)==z[:24]
                entries.append(Entry(word,enc(z,1),t1,oid1,X,j,len(word)))
                stats['entries']+=1
    join_seconds=monotonic()-start-setup
    # Reproducible development sample. Include nonfree palettes explicitly.
    universe=list(palettes())
    rng=Random(20270102)
    sampled=rng.sample(universe,256)
    nonfree=[p for p in universe if len(tb.stab[tb.which[p][0]])>1]
    controls=nonfree[:8]
    query=sampled+controls
    byorbit=defaultdict(list)
    for e in entries:byorbit[e.orbit].append(e)
    masks={D:[] for D in (21,23)}
    witnesses={}
    # Prices are indexed by visible corner action, not by word spellings.
    for n,pal in enumerate(query):
        oid,t=tb.which[pal]
        best={}
        for e in byorbit[oid]:
            for h in tb.stab[oid]:
                d=tb.index[mul(mul(inv(e.transport),h),t)]
                cp=mul(e.corner,bc[d])
                if cp not in ci:raise AssertionError('corner action outside group')
                price=e.cost+b.depth[81*d+e.j]
                if price<best.get(cp,(255,None,None))[0]:
                    best[cp]=(price,e,d)
        for D in (21,23):masks[D].append(sum(v[0]<=D for v in best.values()))
        if n in (0,1,2,3,256,257,258,259):
            for cp,(price,e,d) in list(best.items())[:2]:
                if price>23:continue
                word=list(e.word)+b.path(81*d+e.j)
                x=play(solved,word)
                assert x[24:36]==edge and enc(x,0)==target and enc(x,1)==pal
                assert x[:24]==step(solved[:24],cp) and len(word)==price
                check(x,undo(word),23)
                witnesses[n,cp]=True
    def summary(vals):
        return dict(palettes=len(vals),nonempty=sum(v>0 for v in vals),
                    distinct=sum(vals),min=min(vals),max=max(vals))
    return dict(edge=edge.hex(),named_slice=12,prefix_depth=3,seams=SEAMS,
        stats=stats,opposite_orbits_with_entries=len(byorbit),
        sample={str(D):summary(masks[D][:256]) for D in (21,23)},
        nonfree_controls={str(D):summary(masks[D][256:]) for D in (21,23)},
        dual_replays=len(witnesses),setup_seconds=round(setup,3),
        join_seconds=round(join_seconds,3),total_seconds=round(monotonic()-start,3),
        scope='Exact for this edge, R palette, A-first, frame zero, prefixes '
              'through three and the two fixed seams. The 256 opposite '
              'palettes are a development sample, not a whole slice.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
