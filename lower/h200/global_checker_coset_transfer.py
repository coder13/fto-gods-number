"""Costed multi-arrival B-coset transfer on a frozen mixed bucket.

Canonicalize a head by its unique corner core and then its 81 edge trits.
For heads z with z*h_z=rep, every target rep*g has a B-only continuation
h_z*g from z. Minimize p_z+d_B(h_z*g) over the heads in that coset.
"""
from collections import Counter,defaultdict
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
    colors=sorted({solved[h] for h in S[0]})
    enc=lambda x:bytes(colors.index(x[h]) for h in S[0])
    posts={(s,j):mul(proj(play(bytes(range(60)),u),S[0]),proj(b.trit[j],S[0]))
           for s,u in enumerate(SEAMS) for j in (0,1)}
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    target=bytes(colors.index(v) for v in bytes.fromhex(
        [o['representative'] for row in plan['rows'] for o in row['color_orbits']][12]))
    heads={}
    for x,w in prefixes(3):
      oid,tx=ts.which[enc(x)]
      if len(ts.stab[oid])!=1:continue
      for i in range(3):
       for s,u in enumerate(SEAMS):
        for j in (0,1):
         # The final B trit may land in the named palette.
         y=step(play(step(x,a.trit[i]),u),b.trit[j])
         zo,tz=ts.which[action(target,inv(posts[s,j]))]
         if zo!=oid:continue
         c=ts.index[mul(inv(tx),tz)]
         word=tuple(w)+tuple(a.path(81*c+i))+tuple(u)
         z=play(solved,word)
         yy=step(z,b.trit[j])
         assert enc(yy)==target
         if z not in heads or len(word)<len(heads[z]):heads[z]=word
    setup=monotonic()-start
    # Unique full-state normal form for the right B action.
    cores=[p[:24] for p in b.core]
    ci={p:i for i,p in enumerate(cores)}
    corner={step(solved,p)[:24]:p[:24] for p in b.core}
    assert len(ci)==len(corner)==11520
    trits=[p[24:36] for p in b.trit]
    # Rebase edge permutations to 0..11.
    trits=[bytes(v-24 for v in p) for p in trits]
    ti={p:i for i,p in enumerate(trits)}
    assert len(ti)==81
    def normal(z):
        c=ci[inv(corner[z[:24]])]
        y=step(z,b.core[c])
        rep,t=min((step(y,p),t) for t,p in enumerate(b.trit))
        assert step(step(z,b.core[c]),b.trit[t])==rep
        return rep,c,t
    groups=defaultdict(list)
    for z,w in heads.items():
        rep,c,t=normal(z)
        groups[rep].append((z,w,c,t))
    if not groups:return dict(heads=0,scope='No heads in the frozen panel.')
    rep,rows=max(groups.items(),key=lambda item:(len(item[1]),item[0]))
    # Every distinct canonical representative is a disjoint B coset.
    # Count only the part lying in the named target palette.
    cores=[p[:24] for p in b.core]
    ci={p:i for i,p in enumerate(cores)}
    trits=[bytes(v-24 for v in p[24:36]) for p in b.trit]
    ti={p:i for i,p in enumerate(trits)}
    pricehist=[Counter(b.depth[81*c+t] for c in range(11520)) for t in range(81)]
    tt=[[ti[mul(p,q)] for q in trits] for p in trits]
    totals={str(D):0 for D in (21,23)}
    tuple_totals={str(D):0 for D in (21,23)}
    coset_hist=Counter()
    max_named=0;example=None;dual=0
    multi_gain=Counter();multi_details=[];over_budget=None
    for rep,rows in groups.items():
        individual=[Counter() for _ in rows]
        union_local=Counter()
        js=[j for j,p in enumerate(b.trit) if enc(step(rep,p))==target]
        if not js:continue
        coset_hist[len(js)]+=1
        for j in js:
            if len(rows)==1:
                z,w,c,t=rows[0]
                h=pricehist[tt[t][j]]
                max_named=max(max_named,len(w)+max(h))
                if over_budget is None and len(w)+max(h)>23:
                    ht=tt[t][j]
                    d=max(range(11520),key=lambda c:b.depth[81*c+ht])
                    word=list(w)+b.path(81*d+ht)
                    goal=play(solved,word)
                    assert enc(goal)==target and normal(goal)[0]==rep
                    check(goal,undo(word),len(word))
                    over_budget=dict(state=goal.hex(),restricted_cost=len(word),
                                     solution=''.join(format(m,'x') for m in undo(word)))
                for D in (21,23):
                    n=sum(v for d,v in h.items() if len(w)+d<=D)
                    totals[str(D)]+=n
                    tuple_totals[str(D)]+=n
            else:
                # A target core g is reached from head z by h_z*g.
                # Enumerate only the 11,520 cores at the target trit.
                products=[[ci[mul(cores[c],g)] for g in cores] for z,w,c,t in rows]
                for g in range(11520):
                    costs=[len(w)+b.depth[81*products[ix][g]+tt[t][j]]
                           for ix,(z,w,c,t) in enumerate(rows)]
                    best=min(costs);max_named=max(max_named,best)
                    for D in (21,23):
                        totals[str(D)]+=best<=D
                        tuple_totals[str(D)]+=sum(v<=D for v in costs)
                        union_local[str(D)]+=best<=D
                        for ix,v in enumerate(costs):individual[ix][str(D)]+=v<=D
        if len(rows)>1 and js:
            gain={str(D):union_local[str(D)]-max(v[str(D)] for v in individual)
                  for D in (21,23)}
            multi_gain.update(gain)
            multi_details.append(dict(head_lengths=[len(w) for z,w,c,t in rows],
                                      gain_over_best_head=gain))
    # Exhibit a solved state outside the selected coset and replay it.
    rep,rows=max(groups.items(),key=lambda item:(len(item[1]),item[0]))
    selected_head_count=len(rows)
    for other,other_rows in groups.items():
        if other==rep:continue
        z,w,c,t=other_rows[0]
        for j,p in enumerate(b.trit):
            y=step(other,p)
            if enc(y)!=target:continue
            # other = z*h_z; the extra trit is a charged B word.
            hc=ci[cores[c]]
            word=list(w)+b.path(81*hc+tt[t][j])
            assert play(solved,word)==y and len(word)<=23
            check(y,undo(word),23);dual+=1
            example=dict(state=y.hex(),solution=''.join(format(m,'x') for m in undo(word)),
                         length=len(word),different_canonical=other.hex())
            break
        if example:break
    # Replay a spread of targets using their actual winning arrivals.
    for rep,rows in groups.items():
        if dual>=17:break
        js=[j for j,p in enumerate(b.trit) if enc(step(rep,p))==target]
        for j in js:
            if dual>=17:break
            cg=37
            choices=[]
            for z,w,c,t in rows:
                hc=ci[mul(cores[c],cores[cg])]
                ht=tt[t][j]
                choices.append((len(w)+b.depth[81*hc+ht],w,hc,ht))
            price,w,hc,ht=min(choices,key=lambda v:v[0])
            if price>23:continue
            word=list(w)+b.path(81*hc+ht)
            goal=step(step(rep,b.core[cg]),b.trit[j])
            assert play(solved,word)==goal and len(word)==price
            assert normal(goal)[0]==rep and enc(goal)==target
            check(goal,undo(word),23);dual+=1
    population=1019744590233600000
    return dict(heads=len(heads),cosets=len(groups),
        head_count_histogram=dict(sorted(Counter(map(len,groups.values())).items())),
        named_cosets_by_target_trit_count=dict(coset_hist),
        named_slice=12,named_slice_population=population,
        covered_named_slice=totals,
        duplicate_head_excess={D:tuple_totals[D]-totals[D] for D in totals},
        residual_named_slice={D:population-n for D,n in totals.items()},
        max_named_price_in_generated_cosets=max_named,
        selected_multihead_count=selected_head_count,
        multihead_gain_over_best=dict(multi_gain),multihead_details=multi_details,
        restricted_over_budget_example=over_budget,
        outside_selected_coset_example=example,
        dual_replays=dual,setup_seconds=round(setup,3),
        total_seconds=round(monotonic()-start,3),
        scope='Exact union of generated B cosets on named palette 12. Heads '
              'come from prefixes through three, three A trits, two seams, '
              'and candidate B trits 0/1. Other heads remain open.')

if __name__=='__main__':print(json.dumps(main(),indent=2))
