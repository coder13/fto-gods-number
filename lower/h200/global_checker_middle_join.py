"""Exact full-state union of the two priced five-middle families on slice 1.

Normalize each intermediate state by the unique right-core corner action.
Only equal full 60-site normalized states can share a right-core endpoint.
"""
from functools import lru_cache
import gzip
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_fiber import act, inv, mul, proj
from global_checker_long_middle import catalogue
from global_checker_route import A, B, End
from family_wave_dual import check
from model import frames, play, solved, step, undo


def main():
    started = monotonic()
    selection = json.loads((ROOT/'results/global-checker-middle-complement-candidate.json').read_text())
    original,chosen = selection['original'],selection['chosen']
    rid = selection['slice']
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    side,target = [(r['side'],bytes.fromhex(o['representative']))
                   for r in plan['rows'] for o in r['color_orbits']][rid]
    assert side==0
    anchors = []
    for row in (original,chosen):
        w = tuple(int(c,16) for c in row['word'])
        x = play(frames[row['frame']],w)
        assert x.hex()==row['state']
        anchors.append((x,w))
    left,right = End(A),End(B)
    selected,_,_ = catalogue(left,right,5)
    sites = S[0]
    assert len({proj(p,sites) for p in left.trit})==1
    assert len({proj(p,sites) for p in right.core})==1
    corner = {act(solved[:24],p[:24]):i for i,p in enumerate(right.core)}
    perms = {p[:24]:i for i,p in enumerate(right.core)}
    core_inv = [inv(p) for p in right.core]
    corner_inv = [p[:24] for p in core_inv]
    assert len(corner)==len(perms)==11520
    right_inv = [inv(proj(p,sites)) for p in right.trit]
    minright = [min(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    @lru_cache(None)
    def allowed(c,limit):
        return [(t,left.depth[81*c+t]) for t in range(81) if left.depth[81*c+t]<=limit]
    prepared = [(w,u,inv(proj(u,sites))) for w,u,_ in selected.values()]
    def bases(anchor):
        x,w = anchor
        ci = {act(bytes(x[i] for i in sites),proj(p,sites)):c for c,p in enumerate(left.core)}
        assert len(ci)==11520
        for middle,u,ui in prepared:
            for ib,ti in enumerate(right_inv):
                ca = ci.get(act(act(target,ti),ui))
                if ca is None:
                    continue
                limit = 21-len(w)-len(middle)-minright[ib]
                for ia,da in allowed(ca,limit):
                    cost = len(w)+len(middle)+da
                    p = mul(mul(mul(left.core[ca],left.trit[ia]),u),right.trit[ib])
                    base = step(x,p)
                    g = corner[base[:24]]
                    key = step(base,core_inv[g])
                    yield key,(g,ib,cost,middle,ca,ia)
    def right_choices(record):
        g,ib,cost,_,_,_ = record
        return (c for c in range(11520) if cost+right.depth[81*c+ib]<=21)
    @lru_cache(None)
    def right_count(ib,budget):
        return sum(right.depth[81*c+ib]<=budget for c in range(11520))
    def count(record):
        return right_count(record[1],21-record[2])
    def accepts(record,q):
        g,ib,cost,*_ = record
        cb = perms.get(mul(corner_inv[g],right.core[q][:24]))
        return cb is not None and cost+right.depth[81*cb+ib]<=21
    def output_rank(record,cb):
        return perms[mul(right.core[record[0]][:24],right.core[cb][:24])]
    def replay(anchor,record,cb):
        x,w = anchor
        g,ib,cost,middle,ca,ia = record
        path = left.path(81*ca+ia)+list(middle)+right.path(81*cb+ib)
        y = play(x,path)
        solution = undo(path)+list(undo(w))
        assert len(solution)==cost+right.depth[81*cb+ib]<=21
        assert bytes(y[i] for i in sites)==target
        check(y,solution,21)
        return dict(state=y.hex(),solution=''.join(format(m,'x') for m in solution))
    # The original family has disjoint edge cosets, so normalized keys are unique.
    index = {}
    n1 = 0
    controls = []
    for key,record in bases(anchors[0]):
        assert key not in index
        index[key] = record
        n1 += count(record)
        if len(controls)<4:
            controls.append(replay(anchors[0],record,next(right_choices(record))))
    n2 = overlap = shared_keys = 0
    examples = []
    for key,record in bases(anchors[1]):
        match = index.get(key)
        if match is not None:
            shared_keys += 1
        n2 += count(record)
        if len(controls)<8:
            controls.append(replay(anchors[1],record,next(right_choices(record))))
        if match is None:
            continue
        for cb in right_choices(record):
            if accepts(match,output_rank(record,cb)):
                overlap += 1
                if len(examples)<8:
                    examples.append(replay(anchors[1],record,cb))
    assert n1==original['states'] and n2==chosen['states']
    # Reconcile with the same frozen full-state witness bank.
    bank = set()
    with gzip.open(ROOT/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            y = bytes.fromhex(line.split()[1])
            if bytes(y[i] for i in sites)==target:
                bank.add(y)
    bankkeys = []
    for y in bank:
        q = corner[y[:24]]
        bankkeys.append((y,step(y,core_inv[q]),q))
    b1 = {y for y,key,q in bankkeys if key in index and accepts(index[key],q)}
    b2 = set()
    by_key = {}
    for y,key,q in bankkeys:
        by_key.setdefault(key,[]).append((y,q))
    for key,record in bases(anchors[1]):
        for y,q in by_key.get(key,()):
            if accepts(record,q):
                b2.add(y)
    return dict(slice=rid,scope='Exact union of the two selected free-anchor A-middle-B '
        'families, cost <=21, one word per free edge coset through length five. '
        'Novelty is relative only to the frozen witness bank.',
        original=n1,complement=n2,shared_normalized_keys=shared_keys,overlap=overlap,
        union=n1+n2-overlap,complement_marginal=n2-overlap,
        frozen_bank=len(bank),original_bank_overlap=len(b1),complement_bank_overlap=len(b2),
        shared_bank_overlap=len(b1&b2),union_new_vs_frozen=n1+n2-overlap-len(b1|b2),
        original_normalized_keys=len(index),replay_controls=controls,overlap_examples=examples,
        seconds=round(monotonic()-started,3))


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
