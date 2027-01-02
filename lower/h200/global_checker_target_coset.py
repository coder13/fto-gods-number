"""Target-first charged x H_A u H_B membership and B-coset transfer.

The target is a frozen 24-turn restricted-route example. All trits are
allowed; only prefixes through three and the two recorded seams are used.
This is not an unrestricted distance decision.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from time import monotonic
import json
from global_checker_disjoint_sheets import prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from global_checker_mixed_sheet_union import SEAMS
from model import solved,step,play,undo
from extend23 import check

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ts=Transport(a,S[0])
    previous=json.loads((ROOT/'results/global-checker-coset-transfer.json').read_text())
    target=bytes.fromhex(previous['restricted_over_budget_example']['state'])
    colors=sorted({solved[h] for h in S[0]})
    enc=lambda x:bytes(colors.index(x[h]) for h in S[0])
    ac=[p[:24] for p in a.core];bc=[p[:24] for p in b.core]
    bi={p:i for i,p in enumerate(bc)}
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    Y=corner[target[:24]]
    te=lambda x:bytes(v-24 for v in x[24:36])
    ae=[te(p) for p in a.trit];be=[te(p) for p in b.trit]
    seam=[play(bytes(range(60)),u) for u in SEAMS]
    posts={(s,j):mul(proj(u,S[0]),proj(b.trit[j],S[0]))
           for s,u in enumerate(seam) for j in range(81)}
    edgepairs=[]
    for u in seam:
        table=defaultdict(list)
        for i,p in enumerate(ae):
          for j,q in enumerate(be):
            table[mul(mul(p,te(u)),q)].append((i,j))
        edgepairs.append(table)
    setup=monotonic()-start
    inventory=prefixes(3)
    def find(target,inventory):
        heads={};oldheads={};stats=Counter()
        Y=corner[target[:24]]
        for x,w in inventory:
            oid,tx=ts.which[enc(x)]
            rel=mul(inv(te(x)),te(target))
            X=corner[x[:24]]
            for s,u in enumerate(seam):
              for i,j in edgepairs[s].get(rel,()):
                stats['edge_pairs']+=1
                wanted=action(enc(target),inv(posts[s,j]))
                oy,ty=ts.which[wanted]
                if oy!=oid:continue
                for h in ts.stab[oid]:
                    c=ts.index[mul(mul(inv(tx),h),ty)]
                    d=bi[mul(inv(mul(mul(X,ac[c]),u[:24])),Y)]
                    word=tuple(w)+tuple(a.path(81*c+i))+tuple(SEAMS[s])
                    z=play(solved,word)
                    if step(step(z,b.core[d]),b.trit[j])!=target:continue
                    stats['full_matches']+=1
                    row=(len(word),word,d,j,s,i)
                    if z not in heads or len(word)<heads[z][0]:heads[z]=row
                    if i<3 and any(enc(step(z,b.trit[t]))==enc(target) for t in (0,1)):
                        if z not in oldheads or len(word)<oldheads[z][0]:oldheads[z]=row
        return heads,oldheads,stats
    heads,oldheads,stats=find(target,inventory)
    # Planted full-state controls use all trits, including nonzero seams.
    controls=[]
    for prefix,c,i,s,d,j in (((),137,12,0,211,37),((0,3),9,53,1,71,80)):
        x=play(solved,prefix)
        z=play(x,a.path(81*c+i)+list(SEAMS[s]))
        goal=step(step(z,b.core[d]),b.trit[j])
        found,_,st=find(goal,[(x,prefix)])
        assert z in found and found[z][2:4]==(d,j)
        controls.append(dict(prefix=len(prefix),trits=[i,j],seam=s,
                             recovered=True,edge_pairs=st['edge_pairs']))
    assert heads, 'Frozen target should have its original arrival'
    for z,(p,w,d,j,s,i) in heads.items():
        assert step(step(z,b.core[d]),b.trit[j])==target
    # Here target itself is the coset representative. The map g -> target*g
    # is injective. A head with z*B(d,j)=target reaches target*g by B(d,j)*g.
    trits=[bytes(v-24 for v in p[24:36]) for p in b.trit]
    ti={p:i for i,p in enumerate(trits)}
    tprod=[[ti[mul(p,q)] for q in trits] for p in trits]
    @lru_cache(maxsize=None)
    def cprod(d):return [bi[mul(bc[d],p)] for p in bc]
    js=[j for j,p in enumerate(b.trit) if enc(step(target,p))==enc(target)]
    old=[(p,w,d,j) for p,w,d,j,s,i in oldheads.values()]
    allheads=[(p,w,d,j) for p,w,d,j,s,i in heads.values()]
    def prices(rows):
        best={};owner={}
        for ix,(p,w,d,j) in enumerate(rows):
          cp=cprod(d);tp=tprod[j]
          for c,dc in enumerate(cp):
           for t in js:
            key=81*c+t
            cost=p+b.depth[81*dc+tp[t]]
            if cost<best.get(key,255):
                best[key]=cost;owner[key]=ix
        return best,owner
    best,owner=prices(allheads)
    prior,_=prices(old)
    assert len(best)==11520*len(js)
    counts=lambda v:{str(D):sum(c<=D for c in v.values()) for D in (21,23)}
    total=counts(best);oldcounts=counts(prior)
    samples=0
    for key in sorted(best,key=lambda k:(best[k],k))[::max(1,len(best)//16)]:
        if best[key]>23:continue
        c,t=divmod(key,81)
        p,w,d,j=allheads[owner[key]]
        hc=cprod(d)[c];ht=tprod[j][t]
        word=list(w)+b.path(81*hc+ht)
        goal=step(step(target,b.core[c]),b.trit[t])
        assert play(solved,word)==goal and len(word)==best[key]
        check(goal,undo(word),23);samples+=1
    return dict(target=target.hex(),prefix_depth=3,seams=SEAMS,
        stats=stats,planted_controls=controls,distinct_heads=len(heads),
        previous_restricted_heads=len(old),
        target_stabilizing_trits=js,states_in_named_slice=len(best),
        covered=total,previous_restricted=oldcounts,
        marginal={D:total[D]-oldcounts[D] for D in total},
        target_best_price=best[0],max_price=max(best.values()),
        residual={D:len(best)-v for D,v in total.items()},
        dual_replays=samples,setup_seconds=round(setup,3),
        total_seconds=round(monotonic()-start,3),
        scope='Exact for the frozen target B coset and the stated prefix/seam '
              'language, using native free A palette. No unrestricted exclusion.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
