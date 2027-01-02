"""Exact priced transfer of the frozen atlas along six-turn edge geodesics.

This deliberately restricted family is a diagnostic for target-owned masks.
Its output is not a claim about arbitrary suffixes or historical novelty.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import argparse
import gzip
import json
from random import Random

from global_checker_atlas_edge_transfer_gate import ROOT, SOURCE
from itertools import product
from global_checker_atlas_edge_transfer_gate import apply
from global_checker_guard_slice_seeds import S, inv, transform
from global_checker_interleaved_fiber import inv as pinv, mul, proj, act
from global_checker_route import B, End
from global_checker_stripe_price_masks import read_shells
from inverse_six_test import conjugate
from model import group_actions, identity, moves, play, solved, step, undo, frames
from extend23 import check


def three_paths(edge):
    out=defaultdict(list)
    for w in product(range(16),repeat=3):
        x=edge
        for m in w:x=apply(x,moves[m])
        out[x].append(w)
    return out


def route_requirements():
    gate=ROOT/'results/global-checker-stripe-residual-gate.json'
    rows=json.loads(gate.read_text())['rows']
    backs={r['label']:three_paths(bytes.fromhex(r['edge'])) for r in rows}
    sources=three_paths(SOURCE)
    group=group_actions()
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    reps={bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']}
    routes=defaultdict(dict)
    for gid,(p,c) in enumerate(group):
        ci=inv(c);ren=conjugate(p)
        for x,ws in sources.items():
            edge=bytes(c[x[p[i]-24]] for i in range(24,36))
            for row in rows:
                back=backs[row['label']].get(edge,())
                if not back:continue
                side=row['side'];target=bytes.fromhex(row['selected_palette'])
                u=next(t for t in range(2) if {p[i] for i in S[side]}==set(S[t]))
                for w in ws:
                    for v in back:
                        word=tuple(ren[m] for m in w)+tuple(undo(v))
                        perm=play(identity,word)
                        need={p[perm[i]]:ci[target[j]] for j,i in enumerate(S[side])}
                        assert set(need)==set(S[u])
                        palette=bytes(need[i] for i in S[u])
                        if u==0 and palette not in reps:continue
                        # All feasible projected routes on this panel swap sides.
                        assert u==1
                        routes[row['label']].setdefault((gid,perm,palette),word)
    return rows,routes


def main(execute=False):
    start=perf_counter()
    rows,routes=route_requirements()
    group=group_actions()
    plan=ROOT/'results/global-checker-guard-selected-slices.json'
    recipe=ROOT/'results/global-checker-palette-atlas-slices-recipes.tsv.gz'
    reps=[bytes.fromhex(o['representative']) for row in
          json.loads(plan.read_text())['rows'] for o in row['color_orbits']]
    colors=sorted({solved[i] for i in S[1]})
    needs=defaultdict(list)
    for label,rr in routes.items():
        for (gid,perm,pal),word in rr.items():
            needs[bytes(colors.index(c) for c in pal)].append((label,gid,perm,word))
    b=End(B)
    bc=[p[:24] for p in b.core]
    ci={p:i for i,p in enumerate(bc)}
    cp=[proj(p,S[1]) for p in b.core]
    assert len(ci)==len(set(cp))==11520
    recipes=[]
    with gzip.open(recipe,'rt') as f:
        for line in f:
            sid,q,P,n,c,w=line.split()
            recipes.append((int(sid),bytes.fromhex(q),int(P),int(n),int(c),w))
    assert len(recipes)==262
    # Check the factor identities for every generator arc. These imply
    # equivariance of the compressed palette action for every core word.
    fixed=bytes(range(12))
    assert all(proj(p,S[0])==fixed and p[24:36]==identity[24:36] for p in b.core)
    assert all(p[:24]==identity[:24] and proj(p,S[1])==fixed for p in b.trit)
    arc_checks=0
    for g in range(11520):
        for m in b.moves:
            nxt=ci[mul(bc[g],moves[m][:24])]
            assert cp[nxt]==mul(cp[g],proj(moves[m],S[1]))
            arc_checks+=1
    base_checks=0
    for sid,q,P,n,c,w in recipes:
        z=play(solved,[int(m,16) for m in w])
        y=step(z,b.trit[n])
        assert y[24:36]==SOURCE and bytes(y[i] for i in S[0])==reps[sid]
        assert y[:24]==step(solved,b.core[P])[:24]
        assert bytes(colors[v] for v in act(q,cp[P]))==bytes(y[i] for i in S[1])
        base_checks+=1
    # Check the compressed source formula against actual words, including
    # nonidentity core choices. This audit does not depend on the target join.
    rng=Random(20270102)
    source_checks=0
    for sid,q,P,n,c,w in recipes:
        for d in (0,rng.randrange(1,11520)):
            g=ci[mul(bc[P],bc[d])]
            word=[int(m,16) for m in w]+b.path(81*d+n)
            x=play(solved,word)
            assert len(word)==c+b.depth[81*d+n]
            assert x[24:36]==SOURCE and bytes(x[i] for i in S[0])==reps[sid]
            assert x[:24]==step(solved,b.core[g])[:24]
            assert bytes(x[i] for i in S[1])==bytes(colors[v] for v in act(q,cp[g]))
            if source_checks<4:check(x,undo(word),23)
            source_checks+=1
    pre=perf_counter()-start
    candidates=[]
    projected=Counter()
    minimum={}
    minexample={}
    for rid,(sid,q,P,n,c,w) in enumerate(recipes):
        for g,perm in enumerate(cp):
            required=act(q,perm)
            rr=needs.get(required)
            if not rr:continue
            d=ci[mul(pinv(bc[P]),bc[g])]
            price=c+b.depth[81*d+n]+6
            for label,gid,p,w2 in rr:
                projected[label]+=1
                minimum[label]=min(minimum.get(label,price),price)
                candidate=(price,rid,g,d,gid,p,w2)
                if label not in minexample or candidate<minexample[label]:
                    minexample[label]=candidate
                if price<=23:
                    candidates.append((label,rid,g,d,gid,p,w2,price))
    lookup={r['label']:r for r in rows}
    counts=Counter(t[0] for t in candidates)
    result=dict(route_keys={r['label']:len(routes[r['label']]) for r in rows},
                projected_candidates_before_price={r['label']:projected[r['label']] for r in rows},
                minimum_total_price={r['label']:minimum.get(r['label']) for r in rows},
                priced_candidates={r['label']:counts[r['label']] for r in rows},
                setup_seconds=round(pre,3),source_formula_replays=source_checks,
                core_generator_arc_checks=arc_checks,recipe_base_checks=base_checks,
                input_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in
                    (plan,recipe,ROOT/'results/global-checker-stripe-residual-gate.json')})
    if not execute:
        print(json.dumps(result,indent=2))
        return
    # Replay the cheapest over-budget projected matches as positive controls.
    # These are not credited at 23.
    lookup={r['label']:r for r in rows}
    controls=[]
    for label,(price,rid,g,d,gid,p,w2) in sorted(minexample.items()):
        sid,q,P,n,c,w=recipes[rid]
        sourceword=[int(m,16) for m in w]+b.path(81*d+n)
        source=play(solved,sourceword)
        sp,sc=group[gid]
        y=play(transform(source,sp,sc),w2)
        sol=undo(w2)+[conjugate(sp)[m] for m in undo(sourceword)]
        row=lookup[label]
        assert len(sol)==price and y[24:36]==bytes.fromhex(row['edge'])
        assert bytes(y[i] for i in S[row['side']])==bytes.fromhex(row['selected_palette'])
        check(y,sol,price)
        controls.append((label,price,y.hex(),''.join(format(m,'x') for m in sol)))
    controlpath=ROOT/'results/global-checker-atlas-transfer-controls.tsv'
    controlpath.write_text(''.join('\t'.join(map(str,r))+'\n' for r in controls))
    result['geometric_over_budget_controls']=len(controls)
    result['controls_sha256']=sha256(controlpath.read_bytes()).hexdigest()
    assert len(candidates)<=250000,('candidate cap',len(candidates))
    old=read_shells(ROOT/'results/global-checker-stripe-price-shells.tsv.gz')
    corner={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    from global_checker_stripe_residual_gate import rank
    best={}
    for label,rid,g,d,gid,perm,w2,price in candidates:
        sid,q,P,n,c,w=recipes[rid]
        x=bytearray(solved)
        x[:24]=step(solved,b.core[g])[:24]
        x[24:36]=SOURCE
        for i,v in zip(S[0],reps[sid]):x[i]=v
        for i,v in zip(S[1],act(q,cp[g])):x[i]=colors[v]
        p,co=group[gid]
        y=step(transform(x,p,co),perm)
        row=lookup[label];side=row['side']
        assert y[24:36]==bytes.fromhex(row['edge'])
        assert bytes(y[i] for i in S[side])==bytes.fromhex(row['selected_palette'])
        key=(label,y)
        value=(price,rid,g,d,gid,w2)
        if key not in best or value<best[key]:best[key]=value
    # Reconstruct every retained word and check the full native state.
    hist={r['label']:Counter() for r in rows}
    new={r['label']:Counter() for r in rows}
    examples={}
    for (label,y),(price,rid,g,d,gid,w2) in best.items():
        sid,q,P,n,c,w=recipes[rid]
        sourceword=[int(m,16) for m in w]+b.path(81*d+n)
        source=play(solved,sourceword)
        assert len(sourceword)+6==price
        assert source[:24]==step(solved,b.core[g])[:24]
        assert bytes(source[i] for i in S[1])==bytes(colors[v] for v in act(q,cp[g]))
        p,co=group[gid];ren=conjugate(p)
        sol=undo(w2)+[ren[m] for m in undo(sourceword)]
        assert play(y,sol) in frames and len(sol)==price
        row=lookup[label];side=row['side']
        cs=tuple(row['opposite_colors'])
        r=rank(bytes(y[i] for i in S[1-side]),cs)
        cr=corner[y[:24]]
        excluded=any(bits & (1<<cr) for bits in old.get(label,{}).get(r,{}).values())
        hist[label][price]+=1
        if not excluded:new[label][price]+=1
        examples.setdefault((label,price),(y,sol))
    for y,sol in examples.values():check(y,sol,23)
    result.update(distinct_prices={k:dict(sorted(v.items())) for k,v in hist.items()},
        additions_vs_b9ee={k:dict(sorted(v.items())) for k,v in new.items()},
        native_replays=len(best),geometric_samples=len(examples),
        total_seconds=round(perf_counter()-start,3),
        scope='Only the 262 frozen atlas recipes, every B core and paired '
              'symmetry, followed by exactly six moves whose edge action hits '
              'one of the five stripes. All such routes are side-swapping. '
              'Minimum prices are witnessed, not distances. Marginal compares '
              'only b9ee price masks; B03 is not credited as a new solve.')
    out=ROOT/'results/global-checker-atlas-priced-transfer.json'
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--execute',action='store_true')
    main(p.parse_args().execute)
