"""Exact budgeted union for one fixed A-core/trit four-run fiber.

For each corner g the S1 outcomes are a permutation of the base palettes.
Search only representatives of each base-palette class for a priced witness.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from struct import pack
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from global_checker_unseamed_three_run import act
from global_checker_long_middle import catalogue
from family_wave_dual import check
from model import frames, play, undo


def prior_at_edge(x,base,target,a,b,anchor_cost):
    """Enumerate retained two-run states at this one edge, at budget 21."""
    s = S[0]
    ed = tuple(range(24,36))
    edge = lambda y: bytes(h-24 for h in y[24:36])
    rel = mul(inv(edge(x)),edge(base))
    xs = bytes(x[h] for h in s)
    out = [set(),set()]
    for rev,(left,right) in enumerate(((a,b),(b,a))):
        selected,_,canon = catalogue(left,right,5)
        key,free = canon(rel)
        if not free or key not in selected: continue
        word,mp,_ = selected[key]
        le = [proj(p,ed) for p in left.trit]
        re = {proj(p,ed):i for i,p in enumerate(right.trit)}
        pairs = [(i,re[q]) for i,p in enumerate(le)
                 if (q:=mul(mul(inv(proj(mp,ed)),inv(p)),rel)) in re]
        assert len(pairs)==1
        li,ri = pairs[0]
        if not rev:
            pre = act(act(target,inv(proj(b.trit[ri],s))),inv(proj(mp,s)))
            for ca,p in enumerate(a.core):
                if act(xs,proj(p,s))!=pre: continue
                for cb in range(11520):
                    cost = anchor_cost+len(word)+a.depth[81*ca+li]+b.depth[81*cb+ri]
                    if cost>21: continue
                    path = a.path(81*ca+li)+list(word)+b.path(81*cb+ri)
                    y = play(x,path)
                    assert edge(y)==edge(base) and bytes(y[h] for h in s)==target
                    out[rev].add(y)
        else:
            pre = act(act(act(xs,proj(b.trit[li],s)),proj(mp,s)),proj(a.trit[ri],s))
            for ca,p in enumerate(a.core):
                if act(pre,proj(p,s))!=target: continue
                for cb in range(11520):
                    cost = anchor_cost+len(word)+b.depth[81*cb+li]+a.depth[81*ca+ri]
                    if cost>21: continue
                    path = b.path(81*cb+li)+list(word)+a.path(81*ca+ri)
                    y = play(x,path)
                    assert edge(y)==edge(base) and bytes(y[h] for h in s)==target
                    out[rev].add(y)
    return out


def main():
    start = monotonic()
    a,b = End(A),End(B)
    meta = json.loads((ROOT/'results/global-checker-unseamed-slice6.json').read_text())
    w = tuple(int(c,16) for c in meta['anchor'])
    x = play(frames[meta['anchor_frame']],w)
    c,d = meta['cores']
    i,j,k = meta['trits']
    l = 0
    s,t = S
    fixed = len(w)+a.depth[81*c+i]+a.depth[81*d+k]
    bc = [proj(p,t) for p in b.core]
    at = [proj(p,t) for p in a.trit]
    corners = {p[:24]:n for n,p in enumerate(b.core)}
    assert len(corners)==11520 and b.core[0][:24]==bytes(range(24))
    left,right = inv(a.core[d][:24]),inv(a.core[c][:24])
    f0 = [corners[mul(mul(left,inv(p[:24])),right)] for p in b.core]
    xt = act(bytes(x[h] for h in t),at[i])
    palettes0 = [act(act(act(xt,bc[e]),at[k]),bc[f0[e]]) for e in range(11520)]
    classes = defaultdict(list)
    for e,p in enumerate(palettes0): classes[p].append(e)
    keys = sorted(classes)
    key_index = {p:n for n,p in enumerate(keys)}
    for es in classes.values(): es.sort(key=lambda e:(b.depth[81*e+j],e))
    minright = min(b.depth[81*f+l] for f in range(11520))
    base = play(x,a.path(81*c+i)+b.path(j)+a.path(81*d+k))
    target = bytes(base[h] for h in s)
    corner_states = {act(x[:24],p[:24]):g for g,p in enumerate(b.core)}
    assert len(corner_states)==11520

    def find(g,cid):
        goal = b.core[g][:24]
        found23 = None
        for e in classes[keys[cid]]:
            le = b.depth[81*e+j]
            if fixed+le+minright>23: break
            f = corners[mul(b.core[f0[e]][:24],goal)]
            cost = fixed+le+b.depth[81*f+l]
            if cost<=21: return cost,e,f
            if cost<=23 and found23 is None: found23 = cost,e,f
        return found23

    def belongs(y):
        if y[24:36]!=base[24:36] or bytes(y[h] for h in s)!=target:
            return False
        g = corner_states.get(y[:24])
        if g is None: return False
        p = act(bytes(y[h] for h in t),inv(bc[g]))
        cid = key_index.get(p)
        if cid is None: return False
        witness = find(g,cid)
        return witness is not None and witness[0]<=21

    counts = Counter()
    per_corner = []
    digest = sha256()
    samples = []
    for g in range(11520):
        n21=n23=0
        for cid in range(len(keys)):
            z = find(g,cid)
            if z is None: continue
            cost,e,f = z
            assert cost==fixed+b.depth[81*e+j]+b.depth[81*f+l]
            digest.update(pack('<HHHHB',g,cid,e,f,cost))
            n23 += 1
            n21 += cost<=21
            if len(samples)<32 and (g%257==0 or (g==0 and cid%7==0)):
                path = a.path(81*c+i)+b.path(81*e+j)+a.path(81*d+k)+b.path(81*f+l)
                y = play(x,path)
                sol = undo(path)+undo(w)
                assert y[:24]==act(x[:24],b.core[g][:24])
                assert bytes(y[h] for h in t)==act(keys[cid],bc[g])
                assert bytes(y[h] for h in s)==target and y[24:36]==base[24:36]
                assert len(sol)==cost
                check(y,sol,23)
                samples.append(dict(g=g,base_class=cid,state=y.hex(),
                    solution=''.join(format(m,'x') for m in sol)))
        per_corner.append((n21,n23))
        counts[21] += n21
        counts[23] += n23
    scan = monotonic()-start
    with gzip.open(ROOT/'results/global-checker-unseamed-slice6.tsv.gz','rt') as f:
        old = {bytes.fromhex(line.split()[0]) for line in f}
    forward,reverse = prior_at_edge(x,base,target,a,b,len(w))
    prior = old|forward|reverse
    overlaps = dict(old_fiber=sum(map(belongs,old)),forward=sum(map(belongs,forward)),
                    reverse=sum(map(belongs,reverse)),union=sum(map(belongs,prior)))
    # Cross-check the earlier eight-corner fully replayed pilot.
    pilot = json.loads((ROOT/'results/global-checker-four-run-slice6.json').read_text())
    for row in pilot['per_corner']:
        assert per_corner[row['corner']]==(row['unique21'],row['unique23'])
    assert counts[21]>=overlaps['union'] and counts[23]>=counts[21]
    return dict(slice=6,anchor=meta['anchor'],anchor_frame=meta['anchor_frame'],
        a_cores=[c,d],trits=[i,j,k,l],base_palette_classes=len(keys),
        unpriced_distinct=11520*len(keys),distinct21=counts[21],distinct23=counts[23],
        overlap_prior21=overlaps,marginal21=counts[21]-overlaps['union'],
        prior_union_size=len(prior),corner_count=11520,representative_sha256=digest.hexdigest(),
        per_corner_counts_sha256=sha256(json.dumps(per_corner,separators=(',',':')).encode()).hexdigest(),
        physical_samples=samples,scan_seconds=round(scan,3),seconds=round(monotonic()-start,3),
        scope='Exact costed union for one fixed anchor, two A cores and four trits. '
              'All B cores and all final corner actions are included. The witness '
              'digest uses little-endian <HHHHB> records g,class,e,f,cost in order. '
              'Prior overlap uses the retained depth-5 two-run catalogues and '
              'the slice-6 unseamed fiber at the same anchor. Other anchors and '
              'historical inventories are not reconciled.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
