"""Exact one-turn charged lifts of the pinned pair, with B-block union.

Each word is a real path from its goal frame.  A common move is inserted
at its goal end.  No relation between labelled paths is assumed.  Group
transport and the complete suffix price table determine the exact union
inside each resulting B block.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT, transform
from global_checker_interleaved_fiber import inv, mul
from global_checker_route import B, End
from extend23 import check
from model import frames, group_actions, identity, moves, play, solved, step, undo
from global_checker_index_trace import reduce_prefix


def main():
    start=monotonic()
    path=ROOT/'results/global-checker-complementary-stripe.json'
    data=json.loads(path.read_text())
    b=End(B)
    core={p[:24]:i for i,p in enumerate(b.core)}
    trit={p[24:36]:i for i,p in enumerate(b.trit)}
    visible={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    ci=[inv(p) for p in b.core]
    def unpack(p):
        c,t=core[p[:24]],trit[p[24:36]]
        assert mul(b.core[c],b.trit[t])==p
        return 81*c+t
    def perm(i):
        c,t=divmod(i,81)
        return mul(b.core[c],b.trit[t])
    def norm(z):
        v=step(z,ci[visible[z[:24]]])
        t=min(range(81),key=lambda j:step(v,b.trit[j])[24:36])
        tr=mul(ci[visible[z[:24]]],b.trit[t])
        k=step(z,tr)
        return k,tr
    seeds=[]
    lift_checks=[]
    for e in data['entries']:
        z=bytes.fromhex(e['state'])
        s=tuple(int(c,16) for c in e['solution'])
        g=check(z,s,13)
        assert play(g,undo(s))==z
        seeds.append((g,tuple(undo(s))))
    base=[]
    for source,(g,w) in enumerate(seeds):
        base.append((source,-1,play(g,w),tuple(undo(w))))
        for m in range(16):
            v=reduce_prefix((m,)+w)
            z=play(g,v)
            assert z==play(g,(m,)+w)
            s=tuple(undo(v))
            assert play(z,s)==g and len(s)<=14
            base.append((source,m,z,s))
    groups=defaultdict(dict)
    baseline=defaultdict(dict)
    side=0
    for gi,(p,c) in enumerate(group_actions()):
        pi=inv(p)
        ren=[moves.index(mul(pi,mul(m,p))) for m in moves]
        if {ren[f]%8 for f in B}!=set(B):continue
        side+=1
        for source,m,z,s in base:
            zz=transform(z,p,c)
            ss=tuple(ren[v] for v in s)
            gg=transform(play(z,s),p,c)
            assert gg in frames and play(zz,ss)==gg
            k,t=norm(zz)
            assert step(zz,t)==k
            old=groups[k].get(zz)
            if old is None or len(ss)<len(old[0]):
                groups[k][zz]=(ss,t,(source,m,gi))
            if m==-1:
                baseline[k][zz]=(ss,t,(source,m,gi))
    assert side==288
    # Only enumerate missing suffixes of the cheapest entry, at most 2489
    # for cost <=14. The intersection gives the exact uncovered set.
    missing_by_radius={}
    def missing(r):
        if r not in missing_by_radius:
            missing_by_radius[r]=[perm(i) for i,d in enumerate(b.depth) if d>r]
        return missing_by_radius[r]
    def holes_for(entries):
        rows=sorted(entries.values(),key=lambda r:len(r[0]))
        if not rows:return None
        s,t,_=rows[0]
        ti=inv(t)
        holes=[mul(ti,v) for v in missing(23-len(s))]
        for ss,tt,_ in rows[1:]:
            holes=[u for u in holes if b.depth[unpack(mul(tt,u))]>23-len(ss)]
        return holes
    hist=Counter()
    full=0
    covered=0
    multi=0
    examples=[]
    marginal=0
    new_full=0
    before=0
    for k,entries in groups.items():
        rows=sorted(entries.values(),key=lambda r:len(r[0]))
        assert rows
        multi+=len(rows)>1
        holes=holes_for(entries)
        old_holes=holes_for(baseline.get(k,{}))
        old_count=933120 if old_holes is None else len(old_holes)
        before+=933120-old_count
        marginal+=old_count-len(holes)
        new_full+=not holes and (old_holes is None or bool(old_holes))
        hist[len(holes)]+=1
        full+=not holes
        covered+=933120-len(holes)
        if not holes and len(examples)<4:
            examples.append(dict(key=k.hex(),origins=[list(row[2]) for row in rows]))
    # The full set is closed under these symmetries. Price each orbit once,
    # retaining every distinct entry at the representative. This also prices
    # the stricter selected-slice budget without expanding every B block.
    preserving=[(p,c) for p,c in group_actions()
                if {moves.index(mul(inv(p),mul(m,p)))%8 for m in
                    (moves[f] for f in B)}==set(B)]
    pending=set(groups)
    budget_totals=Counter()
    orbit_prices=[]
    while pending:
        k=min(pending)
        orbit={norm(transform(k,p,c))[0] for p,c in preserving}
        assert orbit<=pending and len(orbit)<=288
        pending-=orbit
        rows=sorted(groups[k].values(),key=lambda r:len(r[0]))
        maps=[]
        for s,t,_ in rows:
            c0,t0=core[t[:24]],trit[t[24:36]]
            cm=[core[mul(b.core[c0],p)[:24]] for p in b.core]
            tm=[trit[mul(b.trit[t0],p)[24:36]] for p in b.trit]
            maps.append((len(s),cm,tm))
        prices=Counter()
        for c in range(11520):
            for t in range(81):
                price=min(cost+b.depth[81*cm[c]+tm[t]] for cost,cm,tm in maps)
                prices[price]+=1
        assert sum(prices.values())==933120
        for budget in (21,22,23):
            n=sum(v for d,v in prices.items() if d<=budget)
            budget_totals[budget]+=len(orbit)*n
        orbit_prices.append(dict(blocks=len(orbit),entries=len(rows),
            within={str(d):sum(v for p,v in prices.items() if p<=d) for d in (21,22,23)}))
    assert budget_totals[23]==covered
    # Independently replay a bounded sample of all entry paths in both models.
    for source,m,z,s in base:
        check(z,s,14)
        lift_checks.append((source,m))
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),
        side_preserving_actions=side,base_lifts=len(base)-len(seeds),
        distinct_B_blocks=len(groups),multi_entry_blocks=multi,
        complete_B_blocks=full,covered_fixed_frame_states=covered,
        baseline_B_blocks=len(baseline),baseline_covered_states=before,
        marginal_states_vs_pinned_symmetry=marginal,
        new_complete_blocks_vs_pinned_symmetry=new_full,
        orbit_price_profiles=orbit_prices,within_budget=dict(budget_totals),
        total_selected_states=len(groups)*933120,
        holes_in_selected_states=len(groups)*933120-covered,
        hole_histogram=sorted(hist.items()),base_dual_replays=len(lift_checks),
        complete_examples=examples,seconds=round(monotonic()-start,3),
        scope='Exact union of the pinned entries, their one-turn goal-end lifts and '
              'B-preserving symmetry images, within their selected B blocks. '
              'No comparison to other catalogues or global novelty claim.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
