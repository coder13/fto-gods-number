"""Count a costed A (B A) B family from one full-state witness.

The first and last checkerboard actions are independent choices. A free
centre palette and a trivial conjugated edge-trit intersection certify
injectivity on full visible states, avoiding enumeration of |A|*|B|.
This is a selected family, not a proof for an entire named slice.
"""
from collections import Counter
import gzip
import json
from time import monotonic

from global_checker_route import A, B, End
from global_checker_guard_slice_seeds import ROOT, S
from model import moves, solved, frames, play, step, undo
from family_wave_dual import check


def inv(p):
    return bytes(p.index(i) for i in range(len(p)))


def mul(p, q):
    return q.translate(p + bytes(256-len(p)))


def proj(p, sites):
    idx = {v:i for i,v in enumerate(sites)}
    return bytes(idx[p[i]] for i in sites)


def act(x, p):
    return bytes(x[i] for i in p)


def hist(end, sites):
    """Price histogram of full labelled actions for each projected action."""
    cs = [proj(p,sites) for p in end.core]
    ts = [proj(p,sites) for p in end.trit]
    ident = bytes(range(len(sites)))
    assert len(set(cs)) == 1 or len(set(ts)) == 1
    out = {}
    for c,pc in enumerate(cs):
        for t,pt in enumerate(ts):
            p = mul(pc,pt)
            h = out.setdefault(p, [0]*12)
            h[end.depth[81*c+t]] += 1
    assert sum(map(sum,out.values())) == 933120
    assert ident in out
    return out


def main():
    start = monotonic()
    left,right = End(A),End(B)
    # Work in the fixed ordering A, u, B, with u a B turn then an A turn.
    e = tuple(range(24,36))
    ta = {proj(p,e) for p in left.trit}
    tb = {proj(p,e) for p in right.trit}
    assert len(ta)==len(tb)==81
    # Distinct double cosets on the edges are disjoint on full states.
    # Retain one actual two-turn middle per coset, at the same charged cost.
    cosets, middles = {}, []
    for b in (m for f in B for m in (f,f+8)):
        for a in (m for f in A for m in (f,f+8)):
            word = (b,a)
            u = play(bytes(range(60)),word)
            ue = proj(u,e)
            common = ta & {mul(mul(ue,p),inv(ue)) for p in tb}
            assert common == {bytes(range(12))}
            edge_products = frozenset(mul(mul(p,ue),q) for p in ta for q in tb)
            assert len(edge_products)==81**2
            canonical = min(edge_products)
            if canonical in cosets:
                assert edge_products == cosets[canonical]
            else:
                assert not any(edge_products & old for old in cosets.values())
                cosets[canonical] = edge_products
                middles.append((word,u,edge_products))
    core = [proj(p,S[0]) for p in left.core]
    assert len(set(core))==11520
    assert len({proj(p,S[0]) for p in left.trit})==1
    assert len({proj(p,S[0]) for p in right.core})==1
    assert len({proj(p,S[0]) for p in right.trit})==81
    # Choose a real, short full-state witness with a free side-0 palette.
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        rows = [(int(r),bytes.fromhex(x),tuple(int(m,16) for m in w))
                for r,x,w in (line.split() for line in f)]
    rows.sort(key=lambda row:(len(row[2]),row[0],row[1]))
    anchor = None
    for tried,(rid,x,w) in enumerate(rows,1):
        palette = bytes(x[i] for i in S[0])
        images = {act(palette,p) for p in core}
        if len(images)==11520:
            anchor = rid,x,w
            break
    assert anchor is not None, 'no free anchor in frozen bank'
    rid,x,w = anchor
    check(x,w,21)
    assert play(x,w) in frames
    assert len(set(x[24:36])) == 12
    assert all(p[24:36] == bytes(range(24,36)) for p in left.core+right.core)
    assert all(p[:24] == bytes(range(24)) for p in left.trit+right.trit)
    corner_group = {p[:24] for p in right.core}
    assert {p[:24] for p in left.core} == corner_group
    assert all(p[:24] in corner_group for p in moves)
    assert len({act(x[:24],p) for p in corner_group}) == 11520
    # Histograms aggregate the other, independent labelled factor. Since
    # the anchor's palette is free, projected products are injective once
    # the edge trits have been identified by their conjugate intersection.
    ha,hb = hist(left,S[0]),hist(right,S[0])
    initial = bytes(x[i] for i in S[0])
    lookup = {act(initial,p):cost for p,cost in ha.items()}
    assert len(lookup)==11520 and len(hb)==81
    core_index = {act(initial,proj(p,S[0])):i for i,p in enumerate(left.core)}
    trit_index = {proj(p,S[0]):i for i,p in enumerate(right.trit)}
    best_left = [min(range(81),key=lambda t:left.depth[81*c+t])
                 for c in range(11520)]
    best_right = [min(range(11520),key=lambda c:right.depth[81*c+t])
                  for t in range(81)]
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    reps = [(r['side'],bytes.fromhex(o['representative']))
            for r in plan['rows'] for o in r['color_orbits']]
    budget = 21-len(w)-2
    counts = []
    # Only side 0 is counted. The second side is not disjoint from it.
    for i,(side,target) in enumerate(reps):
        if side != 0:
            continue
        by_cost, best = Counter(), None
        for uword,u,_ in middles:
            ua = proj(u,S[0])
            for p,bcost in hb.items():
                before_b = act(target,inv(p))
                before_u = act(before_b,inv(ua))
                acost = lookup.get(before_u)
                if acost is None:
                    continue
                ca, ib = core_index[before_u], trit_index[p]
                ia, cb = best_left[ca], best_right[ib]
                cost = len(w)+2+left.depth[81*ca+ia]+right.depth[81*cb+ib]
                candidate = (cost,uword,ca,ia,cb,ib)
                if cost <= 21 and (best is None or candidate < best):
                    best = candidate
                for da,na in enumerate(acost):
                    for db,nb in enumerate(bcost):
                        if na and nb and da+db<=budget:
                            by_cost[len(w)+2+da+db] += na*nb
        n = sum(by_cost.values())
        full = 369600*11520*239500800
        assert 0<=n<=full
        example = None
        if best is not None:
            cost,word,ca,ia,cb,ib = best
            ext = left.path(81*ca+ia)+list(word)+right.path(81*cb+ib)
            y = play(x,ext)
            answer = undo(ext)+list(w)
            assert len(answer)==cost and bytes(y[j] for j in S[0])==target
            check(y,answer,21)
            example = dict(state=y.hex(),solution=''.join(format(m,'x') for m in answer))
        assert bool(n)==bool(example)
        counts.append(dict(slice=i,states=n,remaining=full-n,
                           costs=dict(sorted(by_cost.items())),example=example))
    # Independently replay several concrete products and check that the
    # projected lookup and physical solution have the claimed price.
    samples = 0
    for uword,u,_ in middles:
      for ca in (0, 997, 3988):
        for cb in (0, 1231, 4924):
            da,db=left.depth[81*ca],right.depth[81*cb]
            if da+db>budget:
                continue
            wa,wb=left.path(81*ca),right.path(81*cb)
            y=play(x,wa+list(uword)+wb)
            answer=undo(wa+list(uword)+wb)+list(w)
            check(y,answer,21)
            assert bytes(y[i] for i in S[0]) == act(
                act(act(initial,proj(left.core[ca],S[0])),proj(u,S[0])),
                proj(right.core[cb],S[0]))
            samples += 1
    # Check the same family against the existing positive bank without
    # expanding its products. Edge trits, then the free palette, then corners
    # recover the unique possible factors. Recheck the complete 60 sites.
    edge_index = {}
    for wi,(uword,u,_) in enumerate(middles):
        ue = proj(u,e)
        for ia,p in enumerate(left.trit):
            for ib,q in enumerate(right.trit):
                out = act(x[24:36],mul(mul(proj(p,e),ue),proj(q,e)))
                assert out not in edge_index
                edge_index[out] = wi,ia,ib
    assert len(core_index)==11520
    corner_index = {act(x[:24],p[:24]):p[:24] for p in right.core}
    right_corner = {p[:24]:i for i,p in enumerate(right.core)}
    assert len(corner_index)==len(right_corner)==11520
    overlap = Counter()
    slice_index = {target:i for i,(s,target) in enumerate(reps) if s==0}
    seen = set()
    for _,y,_ in rows:
        si = slice_index.get(bytes(y[j] for j in S[0]))
        if si is None or y in seen:
            continue
        seen.add(y)
        if y[24:36] not in edge_index:
            continue
        wi,ia,ib = edge_index[y[24:36]]
        uword,u,_ = middles[wi]
        # Left trits act trivially on S[0], and right cores do likewise.
        want = act(act(bytes(y[i] for i in S[0]),inv(proj(right.trit[ib],S[0]))),
                   inv(proj(u,S[0])))
        ca = core_index.get(want)
        if ca is None:
            continue
        relative = corner_index.get(y[:24])
        if relative is None:
            continue
        cu = mul(left.core[ca][:24],u[:24])
        cb = right_corner.get(mul(inv(cu),relative))
        if cb is None or left.depth[81*ca+ia]+right.depth[81*cb+ib]>budget:
            continue
        p = mul(mul(mul(mul(left.core[ca],left.trit[ia]),u),right.core[cb]),right.trit[ib])
        if step(x,p)==y:
            overlap[si] += 1
    for row in counts:
        row['overlap_frozen_bank'] = overlap[row['slice']]
        row['new_vs_frozen_bank'] = row['states']-row['overlap_frozen_bank']
    all_costs = Counter(left.depth)
    full_family = len(middles)*sum(na*nb for da,na in all_costs.items()
                                 for db,nb in Counter(right.depth).items()
                                 if da+db<=budget)
    return dict(scope='Exact for this one anchor, fixed order and selected disjoint '
                      'two-turn middle cosets, '
                      'in side 0 only. Counts are full named states, not symmetry '
                      'classes. Other inventories remain unreconciled except '
                      'the explicit frozen witness bank.',
                anchor=dict(slice=rid,state=x.hex(),
                            solving_scramble=''.join(format(m,'x') for m in w),
                            cost=len(w),candidates_checked=tried),
                middle_candidates=64,disjoint_middle_cosets=len(middles),
                middles=[''.join(format(m,'x') for m in word) for word,_,_ in middles],
                edge_intersection=1,free_palette_images=11520,
                budget=21,remaining_for_factors=budget,
                full_named_slice=369600*11520*239500800,
                exact_full_family=full_family,
                symmetry_saturated_upper=min(369600*11520*239500800,576*full_family),
                slices=counts,overlap_frozen_bank=sum(overlap.values()),
                dual_replayed_controls=samples,
                seconds=round(monotonic()-start,3))


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
