"""Join solutions from other archived bodies at equivalent meeting bodies."""
import argparse
from collections import defaultdict, Counter
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
from random import Random
import time

from dual_replay import DualVerifier
from edge_first_canonical import BodyCached
from inverse_six_test import conjugate
from model import corner_tree, frames, group_actions, identity, play, step, undo
from midbody_sym_splice import inverse


def ledger(path):
    result=[]
    with gzip.open(path,'rt') as f:
        for line in f:
            h,x,w=line.split()
            x=bytes.fromhex(x);w=tuple(int(c,16) for c in w) if w!='-' else ()
            if len(x)!=60 or hashlib.sha256(x).hexdigest()!=h:
                raise ValueError('ledger hash')
            if len(w)>23 or play(x,w) not in frames:raise ValueError('ledger solution')
            result.append((x,w))
    if not result or len({x for x,_ in result})!=len(result) or len({x[24:] for x,_ in result})!=1:
        raise ValueError('ledger body')
    return result


def family(folder):
    body=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree())
    result=[]
    for line in (folder/'words.tsv').read_text().splitlines():
        i,w=line.split()
        x=corners[int(i)]+body
        w=tuple(int(c,16) for c in w) if w!='-' else ()
        if len(w)>23 or play(x,w) not in frames:raise ValueError('family solution')
        result.append((x,w))
    if not result or len({x for x,_ in result})!=len(result):raise ValueError('family rows')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('donors',type=Path,nargs='+')
    p.add_argument('--cuts',type=int,nargs='+',default=[8,11,14])
    p.add_argument('--donor-limit',type=int,default=1024)
    p.add_argument('--pair-limit',type=int,default=2000000)
    a=p.parse_args()
    out=a.report.with_suffix('.tsv.gz')
    if (a.report.exists() or out.exists() or a.donor_limit<1 or a.pair_limit<1
        or not all(0<=k<=23 for k in a.cuts)):p.error('invalid bounds or existing output')
    start=time.perf_counter()
    target=ledger(a.target);known={x for x,_ in target}
    cuts=sorted(set(a.cuts))
    actions=group_actions()
    inverses=[(inverse(p),inverse(c)) for p,c in actions]
    canon=BodyCached()
    @lru_cache(maxsize=None)
    def turns(i):
        f=conjugate(actions[i][0])
        return f,inverse(bytes(f))
    def act(x,i):
        p,c=actions[i]
        return step(c,step(x,p))
    def unact(x,i):
        p,c=inverses[i]
        return step(c,step(x,p))
    def meeting(x,w,k):
        y=play(x,w[:k])
        body,ties=canon.min_body(y[24:]);g=ties[0]
        z=act(y,g)
        if z[24:]!=body:raise ValueError('body transporter')
        v=tuple(turns(g)[0][m] for m in w[k:])
        if play(z,v) not in frames:raise ValueError('transported suffix')
        return body,z,g,v
    donors=defaultdict(dict);counts=[]
    rng=Random(20270101)
    for di,folder in enumerate(a.donors):
        rows=family(folder)
        sample=sorted(rng.sample(range(len(rows)),min(a.donor_limit,len(rows))))
        counts.append(dict(available=len(rows),selected=len(sample)))
        for index in sample:
            x,w=rows[index]
            for k in cuts:
                if k>len(w):continue
                body,z,g,v=meeting(x,w,k)
                # Keep shortest suffix for each canonical meeting state.
                old=donors[body].get(z)
                value=(len(v),v,di,index,k,g)
                if old is None or value<old:donors[body][z]=value
    prepared=time.perf_counter()
    found={};pairs=0;matched=0;per_donor=Counter()
    for ti,(x,w) in enumerate(target):
        for k in cuts:
            if k>len(w):continue
            body,z,g,_=meeting(x,w,k)
            if body not in donors:continue
            matched+=1
            prefix=w[:k]
            back=play(identity,undo(prefix))
            for zz,(n,v,di,index,dk,dg) in donors[body].items():
                pairs+=1
                if pairs>a.pair_limit:raise ValueError('pair limit')
                if k+n>23:continue
                xx=step(unact(zz,g),back)
                if xx[24:]!=x[24:]:raise ValueError('target body')
                ww=prefix+tuple(turns(g)[1][m] for m in v)
                candidate=(len(ww),ww,ti,k,di,index,dk,g,dg)
                if xx not in found or candidate<found[xx]:found[xx]=candidate
    joined=time.perf_counter()
    with DualVerifier(3,reverse_physical=True) as dual:
        for x,(_,w,*_) in found.items():dual.add(x,w)
        dual.verify()
    verified=time.perf_counter()
    novel=set(found)-known
    with gzip.open(out,'xt') as f:
        for x in sorted(novel):
            _,w,ti,k,di,index,dk,g,dg=found[x]
            f.write(f'{x.hex()}\t{"".join(format(m,"x") for m in w)}\t'
                    f'{ti}\t{k}\t{di}\t{index}\t{dk}\t{g}\t{dg}\n')
    report=dict(scope='Cross-body positive-only splice. One canonical transporter per '
                      'meeting; donor samples and cuts are bounded. No global credit.',
                target_rows=len(target),donors=counts,cuts=cuts,matched_target_meetings=matched,
                pairs=pairs,joined=len(found),known=len(set(found)&known),novel=len(novel),
                seconds=dict(prepare=prepared-start,join=joined-prepared,
                             dual_verify=verified-joined,total=time.perf_counter()-start),
                target_sha256=hashlib.sha256(a.target.read_bytes()).hexdigest(),
                donor_sha256=[hashlib.sha256((d/'words.tsv').read_bytes()).hexdigest()
                              for d in a.donors],
                evidence_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    with a.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
