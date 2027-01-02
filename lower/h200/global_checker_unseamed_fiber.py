"""Construct and price one unseamed three-run fiber on a weak named slice.

The A cores and three trits are fixed. The B core varies. Its action on
the intermediate S1 palette must be free, making the full states distinct.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_long_middle import catalogue
from global_checker_route import A, B, End
from global_checker_unseamed_three_run import act
from family_wave_dual import check
from model import frames, play, undo


def prior_two_run_hits(states,x,target,a,b,wcost,forward,reverse):
    """Exact intersection with the two retained original-anchor catalogues."""
    s,t = S
    ed = tuple(range(24,36))
    edge = lambda y: bytes(h-24 for h in y[24:36])
    ae,be = [proj(p,ed) for p in a.trit],[proj(p,ed) for p in b.trit]
    corners = {p[:24]:c for c,p in enumerate(b.core)}
    visible = {act(x[:24],p[:24]):c for c,p in enumerate(b.core)}
    assert len(visible)==len(corners)==11520
    assert len({edge(y) for y in states})==1
    hits = []
    for rev,(selected,_,canon) in enumerate((forward,reverse)):
        le,re = (be,ae) if rev else (ae,be)
        e = mul(inv(edge(x)),edge(next(iter(states))))
        key,free = canon(e)
        found = set()
        if not free or key not in selected:
            hits.append(found)
            continue
        word,mp,_ = selected[key]
        re_index = {p:i for i,p in enumerate(re)}
        matches = [(li,re_index[q]) for li,p in enumerate(le)
                   if (q:=mul(mul(inv(proj(mp,ed)),inv(p)),e)) in re_index]
        assert len(matches)==1
        li,ri = matches[0]
        if not rev:
            starts = defaultdict(list)
            for c,p in enumerate(a.core):
                starts[act(bytes(x[h] for h in s),proj(p,s))].append(c)
            pre = act(act(target,inv(proj(b.trit[ri],s))),inv(proj(mp,s)))
            for ca in starts.get(pre,()):
                base = play(x,a.path(81*ca+li)+list(word)+b.path(ri))
                lookup = {act(base[:24],p[:24]):c for c,p in enumerate(b.core)}
                for y in states:
                    cb = lookup.get(y[:24])
                    if cb is None: continue
                    cost = wcost+len(word)+a.depth[81*ca+li]+b.depth[81*cb+ri]
                    if cost<=21 and act(base,b.core[cb])==y: found.add(y)
        else:
            pre = act(act(act(bytes(x[h] for h in s),proj(b.trit[li],s)),
                          proj(mp,s)),proj(a.trit[ri],s))
            lookup = {act(x[:24],p[:24]):c for c,p in enumerate(b.core)}
            for ca,p in enumerate(a.core):
                if act(pre,proj(p,s))!=target: continue
                suffix = mul(mul(mul(b.trit[li],mp),p),a.trit[ri])
                si = inv(suffix)
                for y in states:
                    base = act(y,si)
                    cb = lookup.get(base[:24])
                    if cb is None: continue
                    cost = wcost+len(word)+b.depth[81*cb+li]+a.depth[81*ca+ri]
                    if cost<=21 and act(x,b.core[cb])==base: found.add(y)
        hits.append(found)
    return hits


def main(rid=20,emit=None):
    start = monotonic()
    a,b = End(A),End(B)
    s,t = S
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    target = [bytes.fromhex(o['representative']) for r in plan['rows']
              for o in r['color_orbits']][rid]
    r = json.loads((ROOT/'center-fibers-audit/short-anchor-survey.json').read_text())['slices'][rid]
    w = tuple(int(c,16) for c in r['anchor_word'])
    x = play(frames[r['anchor_frame']],w)
    xs,xt = bytes(x[h] for h in s),bytes(x[h] for h in t)
    ac = [proj(p,s) for p in a.core]
    at = [proj(p,t) for p in a.trit]
    bt = [proj(p,s) for p in b.trit]
    bc = [proj(p,t) for p in b.core]
    free = [len({act(act(xt,p),q) for q in bc})==11520 for p in at]
    best_i = [min((i for i in range(81) if free[i]),
                  key=lambda i:a.depth[81*c+i],default=None) for c in range(11520)]
    best_k = [min(range(81),key=lambda k:a.depth[81*c+k]) for c in range(11520)]
    assert all(i is not None for i in best_i)
    cumulative = [[sum(b.depth[81*c+j]<=d for c in range(11520)) for d in range(12)]
                  for j in range(81)]
    back = defaultdict(list)
    for d,p in enumerate(ac): back[act(target,inv(p))].append(d)
    best = None
    for c,p in enumerate(ac):
        i = best_i[c]
        for j,q in enumerate(bt):
            for d in back.get(act(act(xs,p),q),()):
                k = best_k[d]
                fixed = len(w)+a.depth[81*c+i]+a.depth[81*d+k]
                budget = 21-fixed
                n = 0 if budget<0 else cumulative[j][min(11,budget)]
                item = n,-fixed,c,d,i,j,k
                if best is None or item>best: best=item
    if best is None or best[0]==0:
        return dict(slice=rid,states=0,seconds=round(monotonic()-start,3))
    n,negfixed,c,d,i,j,k = best
    fixed = -negfixed
    states,prices,examples,records = set(),Counter(),[],[]
    dual_checks = 0
    p1,p2 = a.path(81*c+i),a.path(81*d+k)
    for cb in range(11520):
        if fixed+b.depth[81*cb+j]>21: continue
        path = p1+b.path(81*cb+j)+p2
        y = play(x,path)
        assert bytes(y[h] for h in s)==target and y not in states
        sol = undo(path)+undo(w)
        assert len(sol)<=21 and play(y,sol) in frames
        if len(examples)<8 or cb%179==0:
            check(y,sol,21)
            dual_checks += 1
        word = ''.join(format(m,'x') for m in sol)
        if len(examples)<8:
            examples.append(dict(state=y.hex(),solution=word))
        if emit:
            records.append(y.hex()+' '+word+'\n')
        states.add(y)
        prices[len(sol)] += 1
    assert len(states)==n
    build = monotonic()-start
    forward = catalogue(a,b,5)
    reverse = catalogue(b,a,5)
    hits = prior_two_run_hits(states,x,target,a,b,len(w),forward,reverse)
    bank = set()
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            y = bytes.fromhex(line.split()[1])
            if y in states: bank.add(y)
    artifact = None
    if emit:
        raw = ''.join(records).encode()
        Path(emit).write_bytes(gzip.compress(raw,mtime=0))
        artifact = dict(rows=len(records),uncompressed_sha256=sha256(raw).hexdigest())
    return dict(slice=rid,anchor=r['anchor_word'],anchor_frame=r['anchor_frame'],
        cores=[c,d],trits=[i,j,k],middle_core_free=True,states=n,
        prices=dict(sorted(prices.items())),dual_checks=dual_checks,artifact=artifact,
        overlap_two_run=list(map(len,hits)),
        overlap_two_run_joint=len(set.union(*hits)),overlap_frozen=len(bank),
        marginal_vs_two_run_and_frozen=len(states-set.union(bank,*hits)),
        build_seconds=round(build,3),seconds=round(monotonic()-start,3),examples=examples,
        scope='One fixed-trit, fixed-A-core unseamed fiber, budget 21. Comparison '
              'uses both retained depth-5 two-run catalogues at this survey anchor '
              'and the frozen bank only. Other anchors and historical inventories '
              'are not reconciled.')
if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slice',type=int,default=20)
    parser.add_argument('--emit',type=Path)
    args = parser.parse_args()
    print(json.dumps(main(args.slice,args.emit),indent=2))
