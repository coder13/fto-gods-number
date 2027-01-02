"""Count overlaps of three charged anchor families using shared edges.

Only shared edge outputs can belong to two families. For each such edge,
the middle and trits identify the route up to the two cores. The named
palette fixes the left core, and the right core is indexed by corners.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_route import A, B, End
from family_wave_dual import check
from model import frames, play, solved, step, undo


def main():
    started = monotonic()
    data = ROOT/'center-fibers-audit'
    manifest = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets = [(r['side'],bytes.fromhex(o['representative']))
               for r in manifest['rows'] for o in r['color_orbits']]
    short = json.loads((data/'short-anchor-survey.json').read_text())['slices']
    solved_rows = json.loads((data/'short-anchor-solved.json').read_text())['slices']
    old = json.loads((ROOT/'results/global-checker-interleaved-fiber.json').read_text())
    short_overlap = json.loads((data/'short-anchor-overlap.json').read_text())
    short_overlap = {r['slice']:r['overlap'] for r in short_overlap['slices']}
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        bank = {bytes.fromhex(line.split()[1]) for line in f}
    target_ids = {target:i for i,(_,target) in enumerate(targets)}
    bank_by_slice = defaultdict(list)
    for y in bank:
        rid = target_ids.get(bytes(y[i] for i in S[0]))
        if rid is not None:
            bank_by_slice[rid].append(y)
    left,right = End(A),End(B)
    sites,edges = S[0],tuple(range(24,36))
    ta = {proj(p,edges):i for i,p in enumerate(left.trit)}
    tb = {proj(p,edges):i for i,p in enumerate(right.trit)}
    middle,edge_map,cosets = [],{},set()
    for b in right.moves:
        for a in left.moves:
            u = play(bytes(range(60)),(b,a))
            ue = proj(u,edges)
            assert set(ta) & {mul(mul(ue,p),inv(ue)) for p in tb}=={bytes(range(12))}
            coset = frozenset(mul(mul(p,ue),q) for p in ta for q in tb)
            if coset in cosets:
                continue
            assert not any(coset & c for c in cosets)
            cosets.add(coset)
            j = len(middle)
            middle.append(((b,a),u,inv(proj(u,sites))))
            for p,ia in ta.items():
                for q,ib in tb.items():
                    e = mul(mul(p,ue),q)
                    assert e not in edge_map
                    edge_map[e] = (j,ia,ib)
    assert len(middle)==49 and len(edge_map)==49*81**2
    assert len({proj(p,sites) for p in left.trit})==1
    assert len({proj(p,sites) for p in right.core})==1
    assert all(p[24:36]==bytes(edges) for p in left.core+right.core)
    assert all(p[:24]==bytes(range(24)) for p in left.trit+right.trit)
    corner = {act(solved[:24],p[:24]):i for i,p in enumerate(right.core)}
    perms = {p[:24]:i for i,p in enumerate(right.core)}
    assert len(corner)==len(perms)==11520
    @lru_cache(None)
    def inverse_core(i):
        return inv(right.core[i])
    @lru_cache(None)
    def right_prices(ib,limit):
        return [(c,right.depth[81*c+ib]) for c in range(11520)
                if right.depth[81*c+ib]<=limit]
    def edge(x):
        p = bytes(v-24 for v in x[24:36])
        assert set(p)==set(range(12))
        return p
    results = []
    for rid,(side,target) in enumerate(targets):
        assert side==0
        row = short[rid]
        word = tuple(int(m,16) for m in row['anchor_word'])
        anchors = [(solved,(),solved_rows[rid]['states']),
            (play(frames[row['anchor_frame']],word),tuple(undo(word)),row['states']),
            (bytes.fromhex(old['anchor']['state']),
             tuple(int(m,16) for m in old['anchor']['solving_scramble']),old['slices'][rid]['states'])]
        for x,w,_ in anchors:
            assert play(x,w) in frames
        core_indices = []
        for x,_,_ in anchors:
            initial = bytes(x[i] for i in sites)
            ci = {act(initial,proj(p,sites)):c for c,p in enumerate(left.core)}
            assert len(ci)==11520
            core_indices.append(ci)
        # The relative edge permutation determines the middle and both trits.
        candidates = set()
        edge_pairs = {}
        for a,b in ((0,1),(0,2),(1,2)):
            d = mul(inv(edge(anchors[b][0])),edge(anchors[a][0]))
            table = d+bytes(range(12,256))
            n = 0
            for e in edge_map:
                f = e.translate(table)
                if f in edge_map:
                    n += 1
                    candidates.add((a,e))
                    candidates.add((b,f))
            edge_pairs[f'{a}{b}'] = n
        keys = defaultdict(dict)
        for ai,e in candidates:
            x,w,_ = anchors[ai]
            j,ia,ib = edge_map[e]
            _,u,ui = middle[j]
            want = act(act(target,inv(proj(right.trit[ib],sites))),ui)
            ca = core_indices[ai].get(want)
            if ca is None:
                continue
            cost = len(w)+2+left.depth[81*ca+ia]
            if cost>21 or not right_prices(ib,21-cost):
                continue
            p = mul(mul(mul(left.core[ca],left.trit[ia]),u),right.trit[ib])
            base = step(x,p)
            assert edge(base)==mul(edge(x),e)
            assert bytes(base[i] for i in sites)==target
            g = corner[base[:24]]
            key = step(base,inverse_core(g))
            assert key[:24]==solved[:24] and ai not in keys[key]
            keys[key][ai] = (g,ib,cost)
        multiple = Counter()
        for records in keys.values():
            if len(records)<2:
                continue
            endpoints = Counter()
            for ai,(g,ib,cost) in records.items():
                for c,_ in right_prices(ib,21-cost):
                    q = perms[mul(right.core[g][:24],right.core[c][:24])]
                    endpoints[q] |= 1<<ai
            for mask in endpoints.values():
                if mask.bit_count()>1:
                    multiple[mask] += 1
        masks = multiple.copy()
        for ai,(_,_,total) in enumerate(anchors):
            singles = total-sum(n for mask,n in multiple.items() if mask & (1<<ai))
            assert singles>=0
            masks[1<<ai] = singles
        bank_masks = Counter()
        for y in bank_by_slice[rid]:
            mask = 0
            for ai,(x,w,_) in enumerate(anchors):
                hit = edge_map.get(mul(inv(edge(x)),edge(y)))
                if hit is None:
                    continue
                j,ia,ib = hit
                _,u,ui = middle[j]
                want = act(act(target,inv(proj(right.trit[ib],sites))),ui)
                ca = core_indices[ai].get(want)
                if ca is None:
                    continue
                base = step(x,mul(mul(mul(left.core[ca],left.trit[ia]),u),right.trit[ib]))
                g,h = corner[base[:24]],corner.get(y[:24])
                if h is None:
                    continue
                cb = perms.get(mul(inv(right.core[g][:24]),right.core[h][:24]))
                if cb is None:
                    continue
                cost = len(w)+2+left.depth[81*ca+ia]+right.depth[81*cb+ib]
                if cost>21 or step(base,right.core[cb])!=y:
                    continue
                path = left.path(81*ca+ia)+list(middle[j][0])+right.path(81*cb+ib)
                assert len(undo(path)+list(w))==cost
                check(y,undo(path)+list(w),21)
                mask |= 1<<ai
            if mask:
                bank_masks[mask] += 1
        assert sum(n for m,n in bank_masks.items() if m&2)==short_overlap[rid]
        assert sum(n for m,n in bank_masks.items() if m&4)==old['slices'][rid]['overlap_frozen_bank']
        results.append(dict(slice=rid,individual=[a[2] for a in anchors],
            unpriced_edge_intersections=edge_pairs,normalized_shared_keys=sum(
                len(v)>1 for v in keys.values()),membership_masks=dict(sorted(masks.items())),
            union=sum(masks.values()),bank_membership_masks=dict(sorted(bank_masks.items())),
            union_new_vs_frozen=sum(masks.values())-sum(bank_masks.values())))
    return dict(scope='Exact union of the three frozen anchor families in A-middle-B order, '
        'with the 49 selected middle words and full cost at most 21. '
        'Bits 1, 2, 4 denote solved, short, and three-turn anchors. '
        'Reconciles only the frozen witness bank.',bank_states=len(bank),slices=results,
        seconds=round(monotonic()-started,3))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
