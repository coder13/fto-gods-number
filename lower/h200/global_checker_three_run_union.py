"""Count a complete fixed-trit three-run region without expanding its states."""
from collections import Counter
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from global_checker_long_middle import catalogue
from family_wave_dual import check
from model import frames, identity, play, solved, step, undo


def main():
    start = monotonic()
    fiber = json.loads((ROOT/'results/global-checker-three-run-fiber.json').read_text())
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    anchor = selection['chosen']
    w = tuple(int(c,16) for c in anchor['word'])
    x = play(frames[anchor['frame']],w)
    rid = selection['slice']
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    target = [bytes.fromhex(o['representative']) for r in plan['rows']
              for o in r['color_orbits']][rid]
    u,v = map(tuple,fiber['seams'])
    i,j,k = fiber['trits']
    a,b = End(A),End(B)
    s,t = S
    up,vp = play(identity,u),play(identity,v)
    xs,xt = bytes(x[h] for h in s),bytes(x[h] for h in t)
    before = act(act(xt,proj(a.trit[i],t)),proj(up,t))
    assert len({act(before,proj(p,t)) for p in b.core})==11520
    ac = [proj(p,s) for p in a.core]
    back = {act(target,inv(p)):c for c,p in enumerate(ac)}
    assert len(back)==11520
    middle_s = mul(mul(proj(up,s),proj(b.trit[j],s)),proj(vp,s))
    pairs = []
    for c,p in enumerate(ac):
        d = back.get(act(act(xs,p),middle_s))
        if d is not None:
            cost = len(w)+len(u)+len(v)+a.depth[81*c+i]+a.depth[81*d+k]
            if cost<=21:
                pairs.append((c,d,cost))
    # The S1 palette identifies cb, and S0 and edges are fixed. Thus only
    # corner outcomes can collide within a given cb.
    corner_outcomes = {}
    states = set()
    counts, examples = Counter(), []
    first = {c:a.core[c][:24] for c,_,_ in pairs}
    last = {d:a.core[d][:24] for _,d,_ in pairs}
    uc,vc = up[:24],vp[:24]
    for cb,p in enumerate(b.core):
        dcost = b.depth[81*cb+j]
        mid = mul(mul(uc,p[:24]),vc)
        outcomes = {}
        for c,d,cost in pairs:
            total = cost+dcost
            if total>21:
                continue
            corner = mul(mul(first[c],mid),last[d])
            old = outcomes.get(corner)
            if old is None or total<old[0]:
                outcomes[corner] = (total,c,d)
        corner_outcomes[cb] = len(outcomes)
        for total,c,d in outcomes.values():
            counts[total] += 1
            path = (a.path(81*c+i)+list(u)+b.path(81*cb+j)
                    +list(v)+a.path(81*d+k))
            y = play(x,path)
            assert y not in states and bytes(y[h] for h in s)==target
            states.add(y)
            if len(examples)<8:
                sol = undo(path)+list(undo(w))
                assert len(sol)==total and bytes(y[h] for h in s)==target
                check(y,sol,21)
                examples.append(dict(state=y.hex(),solution=''.join(format(m,'x') for m in sol)))
    total = sum(counts.values())
    assert total==len(states) and total>=fiber['states']
    # Join the finite region to the three previously priced families. Each
    # state has the same edge, so recover the middle and trits only once.
    selected_f,_,canon_f = catalogue(a,b,5)
    selected_r,_,canon_r = catalogue(b,a,5)
    ed = tuple(range(24,36))
    edge = lambda y: bytes(h-24 for h in y[24:36])
    edge_trit = lambda end: [proj(p,ed) for p in end.trit]
    ae,be = edge_trit(a),edge_trit(b)
    corners = {p[:24]:c for c,p in enumerate(b.core)}
    visible_b = {act(x[:24],p[:24]):c for c,p in enumerate(b.core)}
    assert len(corners)==len(visible_b)==11520
    sample = next(iter(states))
    assert len({edge(y) for y in states})==1
    hits = [set(),set(),set()]
    for which,row in enumerate((selection['original'],selection['chosen'],selection['chosen'])):
        rev = which==2
        word = tuple(int(c,16) for c in row['word'])
        z = play(frames[row['frame']],word)
        left,right = (b,a) if rev else (a,b)
        le,re = (be,ae) if rev else (ae,be)
        selected,canon = (selected_r,canon_r) if rev else (selected_f,canon_f)
        e = mul(inv(edge(z)),edge(sample))
        key,free = canon(e)
        if not free or key not in selected:
            continue
        middle,mp,_ = selected[key]
        me = proj(mp,ed)
        re_index = {p:n for n,p in enumerate(re)}
        matches = [(li,re_index[q]) for li,p in enumerate(le)
                   if (q:=mul(mul(inv(me),inv(p)),e)) in re_index]
        assert len(matches)==1
        li,ri = matches[0]
        if not rev:
            ci = {act(bytes(z[h] for h in s),proj(p,s)):c for c,p in enumerate(a.core)}
            ca = ci.get(act(act(target,inv(proj(b.trit[ri],s))),inv(proj(mp,s))))
            if ca is None: continue
            base = play(z,a.path(81*ca+li)+list(middle)+b.path(ri))
            lookup = {act(base[:24],p[:24]):c for c,p in enumerate(b.core)}
            for y in states:
                # Recover the B core by the unique corner action on base.
                cb = lookup.get(y[:24])
                if cb is None: continue
                cost = (len(word)+len(middle)+a.depth[81*ca+li]+b.depth[81*cb+ri])
                if cost<=21 and step_fast(base,b.core[cb])==y:
                    hits[which].add(y)
        else:
            before = act(act(act(bytes(z[h] for h in s),proj(b.trit[li],s)),
                             proj(mp,s)),proj(a.trit[ri],s))
            ca = next((c for c,p in enumerate(a.core) if act(before,proj(p,s))==target),None)
            if ca is None: continue
            suffix = mul(mul(mul(b.trit[li],mp),a.core[ca]),a.trit[ri])
            si = inv(suffix)
            lookup = {act(z[:24],p[:24]):c for c,p in enumerate(b.core)}
            for y in states:
                base = step_fast(y,si)
                cb = lookup.get(base[:24])
                if cb is None: continue
                cost = len(word)+len(middle)+b.depth[81*cb+li]+a.depth[81*ca+ri]
                if cost<=21 and step_fast(z,b.core[cb])==base:
                    hits[which].add(y)
    assert not hits[0]&hits[1]
    bank = set()
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            y = bytes.fromhex(line.split()[1])
            if y in states: bank.add(y)
    return dict(slice=rid,anchor=anchor['word'],seams=[u,v],trits=[i,j,k],
        affordable_outer_pairs=len(pairs),states=total,
        nonempty_middle_cores=sum(v>0 for v in corner_outcomes.values()),
        max_corners_per_middle_core=max(corner_outcomes.values()),
        cheapest_prices=dict(sorted(counts.items())),examples=examples,
        overlap_prior_families=list(map(len,hits)),overlap_frozen=len(bank),
        marginal_vs_prior_and_frozen=len(states-set.union(bank,*hits)),
        seconds=round(monotonic()-start,3),
        scope='Exact distinct fixed-frame states for this anchor, seams and trits. '
        'Other trits and route families may overlap. No global novelty claimed.')


def step_fast(x,p):
    return p.translate(x+bytes(256-len(x)))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
