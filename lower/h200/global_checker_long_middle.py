"""Price disjoint checkerboard families using longer middle words.

Retain one physical word for each edge double coset with trivial trit
intersection. Distinct cosets give disjoint full states for a fixed anchor.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from family_wave_dual import check
from model import allow, frames, identity, moves, play, solved, step, undo


def catalogue(left,right,depth):
    edges = tuple(range(24,36))
    ta = [proj(p,edges) for p in left.trit]
    tb = [proj(p,edges) for p in right.trit]
    # The right trit group is four independent rotations of disjoint triples.
    cycles = []
    for m in right.moves[::2]:
        p = proj(moves[m],edges)
        a = min(i for i in range(12) if p[i]!=i)
        b,c = p[a],p[p[a]]
        assert p[c]==a and len({a,b,c})==3
        cycles.append((a,b,c))
    assert len(set(i for c in cycles for i in c))==12
    generated = {bytes(range(12))}
    for a,b,c in cycles:
        p = bytearray(range(12))
        p[a],p[b],p[c] = b,c,a
        generated |= {mul(q,bytes(p)) for q in generated} | {
            mul(q,mul(bytes(p),bytes(p))) for q in generated}
    assert generated==set(tb)
    tables = [p+bytes(range(12,256)) for p in ta]
    def right_min(v):
        w = bytearray(v)
        for a,b,c in cycles:
            if v[b]<v[a] and v[b]<v[c]:
                w[a],w[b],w[c] = v[b],v[c],v[a]
            elif v[c]<v[a] and v[c]<v[b]:
                w[a],w[b],w[c] = v[c],v[a],v[b]
        return bytes(w)
    @lru_cache(None)
    def canonical(u):
        keys = {right_min(u.translate(t)) for t in tables}
        return min(keys),len(keys)==81
    # Compare the fast canonical form with all 6,561 products on controls.
    for word in [(),(0,),(3,0),(4,1,6),(0,7,2,4)]:
        u = proj(play(identity,word),edges)
        key,free = canonical(u)
        brute = {mul(mul(p,u),q) for p in ta for q in tb}
        assert key==min(brute) and free==(len(brute)==81**2)
    chosen = {}
    for b in right.moves:
        for a in left.moves:
            u = play(identity,(b,a))
            key,free = canonical(proj(u,edges))
            assert free
            chosen.setdefault(key,((b,a),u,True))
    assert len(chosen)==49
    counts = Counter()
    def visit(word,p):
        key,free = canonical(proj(p,edges))
        counts[len(word),'free' if free else 'nonfree'] += 1
        if free and (key not in chosen or
                     (not chosen[key][2] and len(word)<len(chosen[key][0]))):
            chosen[key] = (word,p,False)
        if len(word)==depth:
            return
        for m in range(16):
            if not word or allow[16*word[-1]+m]:
                visit(word+(m,),step(p,moves[m]))
    visit((),identity)
    return chosen,counts,canonical


def main(depth, catalog_only):
    started = monotonic()
    left,right = End(A),End(B)
    selected,words,canonical = catalogue(left,right,depth)
    middles = list(selected.values())
    by_length = Counter(len(w) for w,_,_ in middles)
    summary = dict(max_middle_depth=depth,retained_by_length=dict(sorted(by_length.items())),
        legacy_cosets=sum(old for _,_,old in middles),
        normalized_word_counts={f'{d}_{kind}':n for (d,kind),n in sorted(words.items())})
    if catalog_only:
        return dict(**summary,seconds=round(monotonic()-started,3))
    assert len({proj(p,S[0]) for p in left.trit})==1
    assert len({proj(p,S[0]) for p in right.core})==1
    assert all(p[24:36]==bytes(range(24,36)) for p in left.core+right.core)
    assert all(p[:24]==bytes(range(24)) for p in left.trit+right.trit)
    assert len({act(solved[:24],p[:24]) for p in right.core})==11520
    sites = S[0]
    targets = [(r['side'],bytes.fromhex(o['representative']))
               for r in json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())['rows']
               for o in r['color_orbits']]
    survey = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices']
    old = json.loads((ROOT/'results/global-checker-anchor-union-all.json').read_text())['slices']
    lhist = [Counter(left.depth[81*c+t] for t in range(81)) for c in range(11520)]
    rcum = [[sum(right.depth[81*c+t]<=d for c in range(11520)) for d in range(12)]
            for t in range(81)]
    prepared = [(w,legacy,u,inv(proj(u,sites))) for w,u,legacy in middles]
    right_inv = [inv(proj(p,sites)) for p in right.trit]
    edges = tuple(range(24,36))
    ta = [proj(p,edges) for p in left.trit]
    tb = {proj(p,edges):i for i,p in enumerate(right.trit)}
    corners = {p[:24]:i for i,p in enumerate(right.core)}
    visible_corner = {act(solved[:24],p[:24]):i for i,p in enumerate(right.core)}
    assert len(corners)==len(visible_corner)==11520
    def edge(x):
        return bytes(v-24 for v in x[24:36])
    target_ids = {target:i for i,(_,target) in enumerate(targets)}
    bank = defaultdict(set)
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            y = bytes.fromhex(line.split()[1])
            rid = target_ids.get(bytes(y[i] for i in sites))
            if rid is not None:
                bank[rid].add(y)
    best_l = [min(range(81),key=lambda t:left.depth[81*c+t]) for c in range(11520)]
    best_r = [min(range(11520),key=lambda c:right.depth[81*c+t]) for t in range(81)]
    rows = []
    for rid,(side,target) in enumerate(targets):
        assert side==0
        s = survey[rid]
        w = tuple(int(m,16) for m in s['anchor_word'])
        x = play(frames[s['anchor_frame']],w)
        initial = bytes(x[i] for i in sites)
        ci = {act(initial,proj(p,sites)):i for i,p in enumerate(left.core)}
        assert len(ci)==11520
        counts,example = Counter(),None
        for middle,legacy,u,ui in prepared:
            length = len(middle)
            budget = 21-len(w)-length
            if budget<0:
                continue
            n = 0
            for ib,ti in enumerate(right_inv):
                ca = ci.get(act(act(target,ti),ui))
                if ca is None:
                    continue
                add = sum(v*rcum[ib][min(11,budget-d)] for d,v in lhist[ca].items() if d<=budget)
                n += add
                if add and length>2 and example is None:
                    ia,cb = best_l[ca],best_r[ib]
                    path = left.path(81*ca+ia)+list(middle)+right.path(81*cb+ib)
                    y = play(x,path)
                    solution = undo(path)+list(undo(w))
                    assert len(solution)<=21 and bytes(y[i] for i in sites)==target
                    check(y,solution,21)
                    example = dict(state=y.hex(),solution=''.join(format(m,'x') for m in solution),
                                   middle=''.join(format(m,'x') for m in middle))
            counts[length,legacy] += n
        legacy_count = sum(n for (d,legacy),n in counts.items() if legacy)
        assert legacy_count==old[rid]['individual'][1]==s['states']
        cumulative = [sum(n for (d,_),n in counts.items() if d<=k) for k in range(depth+1)]
        assert all(a<=b for a,b in zip(cumulative,cumulative[1:]))
        bank_costs = Counter()
        for y in bank[rid]:
            e = mul(inv(edge(x)),edge(y))
            key,free = canonical(e)
            if not free or key not in selected:
                continue
            middle,u,_ = selected[key]
            ue = proj(u,edges)
            matches = [(ia,tb[q]) for ia,p in enumerate(ta)
                       if (q:=mul(mul(inv(ue),inv(p)),e)) in tb]
            assert len(matches)==1
            ia,ib = matches[0]
            ui = inv(proj(u,sites))
            ca = ci.get(act(act(target,right_inv[ib]),ui))
            if ca is None:
                continue
            base = play(x,left.path(81*ca+ia)+list(middle)+right.path(ib))
            g = visible_corner[base[:24]]
            h = visible_corner.get(y[:24])
            if h is None:
                continue
            cb = corners.get(mul(inv(right.core[g][:24]),right.core[h][:24]))
            if cb is None or step(base,right.core[cb])!=y:
                continue
            cost = len(w)+len(middle)+left.depth[81*ca+ia]+right.depth[81*cb+ib]
            if cost>21:
                continue
            path = left.path(81*ca+ia)+list(middle)+right.path(81*cb+ib)
            check(y,undo(path)+list(undo(w)),21)
            bank_costs[len(middle)] += 1
        assert bank_costs[2]==0, 'legacy overlap differs from three-anchor audit'
        rows.append(dict(slice=rid,legacy=legacy_count,by_max_middle=cumulative,
                         added=cumulative[-1]-legacy_count,
                         bank_overlap_by_middle=dict(sorted(bank_costs.items())),
                         new_vs_frozen=cumulative[-1]-sum(bank_costs.values()),example=example))
    return dict(**summary,scope='Exact full-state counts per slice for its chosen short '
        'anchor, A-middle-B order, and one word per free edge double coset. '
        'Different anchors are not merged. The chosen catalogue can omit other '
        'full-state routes in the same edge coset.',budget=21,slices=rows,
        seconds=round(monotonic()-started,3))


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,default=4,choices=range(2,6))
    ap.add_argument('--catalogue-only',action='store_true')
    args = ap.parse_args()
    print(json.dumps(main(args.depth,args.catalogue_only),indent=2))
