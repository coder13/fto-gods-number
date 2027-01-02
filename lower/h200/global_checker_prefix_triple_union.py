"""Bounded exact union for source 0, prefix 0, and unit-price three-run triples.

Compares full B orbits, not just the selected-center projection.
"""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter
import json
from global_checker_short_triple_inventory import inputs, A, B, S, ROOT
from global_checker_route import End
from model import identity, moves, play, step
from extend23 import inverse


def canonical(x, end):
    # The B core and trit factors have disjoint supports and commute.
    c = min(range(len(end.core)), key=lambda i: bytes(x[j] for j in end.core[i][:24]))
    y = step(x, end.core[c])
    t = min(range(len(end.trit)), key=lambda i: step(y, end.trit[i]))
    return step(y, end.trit[t]), c, t


def main():
    start = perf_counter()
    frame, entrances, sources = inputs()
    end = End(B)
    assert max(end.depth) == 11
    prefix = (0,)
    x = play(sources[0], prefix)
    sites = S[0]
    wanted = bytes(frame[i] for i in sites)
    accepted = {}
    for side in (0, 1):
        boards = (A, B)
        turns = [tuple(m for f in boards[b] for m in (f, f+8)) for b in (side,1-side,side)]
        for w in product(*turns):
            y = play(x, w)
            if bytes(y[i] for i in sites) != wanted:
                continue
            p = play(identity, w)
            if p not in accepted or w < accepted[p]:
                accepted[p] = w
    assert len(accepted) == 15

    # Store each source as its canonical B-orbit key and the inverse
    # transporter from that key to the source. Check freeness explicitly.
    records = defaultdict(list)
    def insert(y, cost, label, word):
        key, c, t = canonical(y, end)
        assert len({bytes(y[j] for j in p[:24]) for p in end.core}) == 11520
        assert len({step(y, p)[24:36] for p in end.trit}) == 81
        back_c, back_t = inverse(end.core[c]), inverse(end.trit[t])
        assert step(step(key, back_c), back_t) == y
        records[key].append((cost, label, word, back_c, back_t))
    for i,(y,w) in enumerate(zip(sources, entrances)):
        insert(y, 5+len(w), 'base', w)
    baseline_keys = set(records)
    for p,w in accepted.items():
        y = step(x,p)
        insert(y, 5+len(entrances[0])+len(prefix)+len(w), 'extra', tuple(prefix)+w)

    ci = {p:i for i,p in enumerate(end.core)}
    ti = {p:i for i,p in enumerate(end.trit)}
    bridges = []
    for rows in records.values():
        bases = [r for r in rows if r[1] == 'base']
        extras = [r for r in rows if r[1] == 'extra']
        assert len(bases) == 1
        _, _, bw, bc, bt = bases[0]
        bi = entrances.index(list(bw)) if list(bw) in entrances else entrances.index(bw)
        for cost, _, w, ec, et in extras:
            c = ci[step(inverse(bc), ec)]
            t = ti[step(inverse(bt), et)]
            j = 81*c+t
            bridge = end.path(j)
            target = play(sources[0], w)
            assert play(sources[bi], bridge) == target
            assert 5 + len(entrances[bi]) + len(bridge) <= cost
            bridges.append(dict(extra_word=''.join(format(m,'x') for m in w),
                base_source=bi, b_bridge=''.join(format(m,'x') for m in bridge),
                extra_price=cost, base_bridge_price=5+len(entrances[bi])+len(bridge)))
    union_count = Counter()
    improved = Counter()
    added = Counter()
    hist = Counter()
    for key, rows in records.items():
        # Prices at each of the 933120 distinct states of this orbit.
        base = bytearray([255])*933120
        best = bytearray([255])*933120
        for cost,label,w,bc,bt in rows:
            cm = [ci[step(bc,p)] for p in end.core]
            tm = [ti[step(bt,p)] for p in end.trit]
            dest = base if label=='base' else best
            for c,cc in enumerate(cm):
                for t,tt in enumerate(tm):
                    j=81*cc+tt
                    price=cost+end.depth[81*c+t]
                    if price<dest[j]:
                        dest[j]=price
        for old,new in zip(base,best):
            hist[min(old,new)] += 1
            for budget in (21,23):
                union_count[budget] += min(old,new)<=budget
                added[budget] += old>budget and new<=budget
                improved[budget] += old<=budget and new<old
    assert len(baseline_keys)==15
    assert all(union_count[k]-added[k]==15*933120 for k in (21,23))
    n=1019744590233600000
    out=dict(grammar='15 pinned sources; extras use source 0, move 0, unit ABA/BAB, then any B word; access cost 5',
        accepted_distinct_triples=len(accepted),baseline_orbits=len(baseline_keys),
        combined_orbits=len(records),new_orbits=len(set(records)-baseline_keys),
        union_distinct=dict(union_count),added_distinct=dict(added),
        improved_existing_prices=dict(improved),remaining={k:n-v for k,v in union_count.items()},
        price_histogram=dict(sorted(hist.items())),seconds=round(perf_counter()-start,3),
        bridges=sorted(bridges,key=lambda r:r['extra_word']),
        scope='Fixed decoded slice 12; exact union for this finite grammar only. Full-state B-orbit keys and shortest B prices. No historical novelty or global coverage claim.')
    (ROOT/'results/global-checker-prefix-triple-union.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    main()
