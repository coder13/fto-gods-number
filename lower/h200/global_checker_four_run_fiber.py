"""Compact four-run fibers on a weak slice, priced and deduplicated.

Fix A cores and all trits. For each final corner action, the first B core
uniquely determines the second. Enumerate only selected corner actions.
"""
from collections import Counter
from hashlib import sha256
import gzip
import json
import random
from pathlib import Path
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from global_checker_unseamed_three_run import act
from global_checker_unseamed_fiber import prior_two_run_hits
from global_checker_long_middle import catalogue
from family_wave_dual import check
from model import frames, play, undo


def main(emit=None):
    t0 = monotonic()
    a,b = End(A),End(B)
    meta = json.loads((ROOT/'results/global-checker-unseamed-slice6.json').read_text())
    w = tuple(int(c,16) for c in meta['anchor'])
    x = play(frames[meta['anchor_frame']],w)
    c,d = meta['cores']
    i,j,k = meta['trits']
    l = 0
    s,t = S
    at = [proj(p,t) for p in a.trit]
    bc = [proj(p,t) for p in b.core]
    corner = {p[:24]:n for n,p in enumerate(b.core)}
    assert len(corner)==11520 and set(corner)=={p[:24] for p in a.core}
    ac,ad = a.core[c][:24],a.core[d][:24]
    ic,id_ = inv(ac),inv(ad)
    pre = [mul(mul(id_,inv(p[:24])),ic) for p in b.core]
    fixed = len(w)+a.depth[81*c+i]+a.depth[81*d+k]
    pair_prices = Counter()
    left_prices = Counter(b.depth[81*e+j] for e in range(11520))
    right_prices = Counter(b.depth[81*f+l] for f in range(11520))
    for p,n in left_prices.items():
        for q,m in right_prices.items():
            pair_prices[fixed+p+q] += n*m
    xt = act(bytes(x[h] for h in t),at[i])
    mid = [act(act(xt,p),at[k]) for p in bc]
    assert b.core[0][:24]==bytes(range(24))
    f0 = [corner[p] for p in pre]
    palettes0 = [act(mid[e],bc[f]) for e,f in enumerate(f0)]
    unpriced_per_corner = len(set(palettes0))
    base = play(x,a.path(81*c+i)+b.path(j)+a.path(81*d+k))
    target = bytes(base[h] for h in s)
    with gzip.open(ROOT/'results/global-checker-unseamed-slice6.tsv.gz','rt') as f:
        old = {bytes.fromhex(line.split()[0]) for line in f}
    assert len(old)==11520
    rng = random.Random(41501)
    gs = [0]+sorted(rng.sample(range(1,11520),7))
    all21,all23 = set(),set()
    costs = Counter()
    records = []
    samples = []
    per_corner = []
    for g in gs:
        goal = b.core[g][:24]
        corner_state = act(x[:24],goal)
        best = {}
        eligible = Counter()
        for e,p in enumerate(pre):
            f = corner.get(mul(p,goal))
            assert f is not None
            # The corner group determines B_f = B_f0 B_g. Its S1 action
            # therefore transports every unpriced palette by the same bijection.
            assert bc[f]==mul(bc[f0[e]],bc[g])
            cost = fixed+b.depth[81*e+j]+b.depth[81*f+l]
            if cost<=21: eligible[21] += 1
            if cost<=23: eligible[23] += 1
            if cost>23: continue
            palette = act(mid[e],bc[f])
            if palette not in best or cost<best[palette][0]:
                best[palette] = (cost,e,f)
        per_corner.append(dict(corner=g,tuples21=eligible[21],tuples23=eligible[23],
            unique21=sum(cost<=21 for cost,_,_ in best.values()),unique23=len(best)))
        for palette,(cost,e,f) in best.items():
            y = bytearray(base)
            y[:24] = corner_state
            for h,v in zip(t,palette): y[h] = v
            y = bytes(y)
            assert y not in all23 and bytes(y[h] for h in s)==target
            path = a.path(81*c+i)+b.path(81*e+j)+a.path(81*d+k)+b.path(81*f+l)
            assert len(path)+len(w)==cost and play(x,path)==y
            sol = undo(path)+undo(w)
            check(y,sol,23)
            word = ''.join(format(m,'x') for m in sol)
            if emit:
                records.append(y.hex()+' '+word+'\n')
            if len(samples)<4:
                samples.append(dict(state=y.hex(),solution=''.join(format(m,'x') for m in sol)))
            all23.add(y)
            if cost<=21: all21.add(y)
            costs[cost] += 1
    built = monotonic()-t0
    # Compare at the same <=21 budget with the retained two-run catalogues.
    hits = prior_two_run_hits(all21,x,target,a,b,len(w),catalogue(a,b,5),catalogue(b,a,5))
    prior = old|set.union(*hits)
    artifact = None
    if emit:
        raw = ''.join(records).encode()
        Path(emit).write_bytes(gzip.compress(raw,mtime=0))
        artifact = dict(rows=len(records),uncompressed_sha256=sha256(raw).hexdigest())
    return dict(slice=6,anchor=meta['anchor'],anchor_frame=meta['anchor_frame'],
        a_cores=[c,d],trits=[i,j,k,l],corner_indices=gs,
        tested_pairs=len(gs)*11520,distinct21=len(all21),distinct23=len(all23),
        overlap_old_fiber21=len(all21&old),overlap_two_run21=list(map(len,hits)),
        overlap_prior_union21=len(all21&prior),marginal21=len(all21-prior),
        all_corner_tuple_upper21=sum(n for d,n in pair_prices.items() if d<=21),
        all_corner_tuple_upper23=sum(n for d,n in pair_prices.items() if d<=23),
        unpriced_distinct_per_corner=unpriced_per_corner,
        all_corner_distinct_upper=11520*unpriced_per_corner,
        per_corner=per_corner,prices23=dict(sorted(costs.items())),dual_replays=len(all23),
        artifact=artifact,examples=samples,
        build_seconds=round(built,3),seconds=round(monotonic()-t0,3),
        scope='Eight fixed corner actions only. Every retained full state has a native '
              'replay and independent physical replay. The <=21 marginal is '
              'against the slice-6 unseamed fiber and both retained two-run catalogues '
              'at the same anchor. Other anchors and historical inventories are untested.')


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--emit',type=Path)
    args = parser.parse_args()
    print(json.dumps(main(args.emit),indent=2))
