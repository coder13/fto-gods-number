"""Share archived prefixes and suffixes with commuting trace reduction."""
import argparse
from collections import defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import time

from cross_body_splice import family, ledger, inverse
from global_checker_index_trace_next import reduce_prefix
from dual_replay import DualVerifier
from edge_first_canonical import BodyCached
from inverse_six_test import conjugate
from model import frames, group_actions, identity, play, step, undo


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('target',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('donors',type=Path,nargs='+')
    p.add_argument('--cuts',type=int,nargs='+',default=[8,11,14])
    p.add_argument('--pair-limit',type=int,default=2000000)
    p.add_argument('--slack',type=int,default=3)
    p.add_argument('--remaining',type=Path)
    a=p.parse_args()
    out=a.report.with_suffix('.tsv.gz')
    if (a.report.exists() or out.exists() or a.pair_limit<1 or not 0<=a.slack<=8
        or not all(0<=k<=23 for k in a.cuts)):p.error('invalid bounds or output exists')
    t=time.perf_counter()
    target=ledger(a.target);known={x for x,_ in target};body=target[0][0][24:]
    sources=[target]+[family(d) for d in a.donors]
    actions=group_actions()
    invs=[(inverse(p),inverse(c)) for p,c in actions]
    canon=BodyCached()
    @lru_cache(maxsize=None)
    def turns(i):
        f=conjugate(actions[i][0])
        return f,inverse(bytes(f))
    def apply(x,pair):
        p,c=pair
        return step(c,step(x,p))
    # Any prefix is a legal move sequence from every target. Its original
    # starting state is irrelevant. Retain an origin for reproducibility.
    prefixes={}
    donors=defaultdict(dict)
    cuts=sorted(set(a.cuts))
    for si,rows in enumerate(sources):
        for ri,(x,w) in enumerate(rows):
            for k in cuts:
                if k>len(w):continue
                u=w[:k]
                prefixes.setdefault(u,(si,ri))
                y=play(x,u)
                b,ts=canon.min_body(y[24:]);g=ts[0]
                z=apply(y,actions[g])
                v=tuple(turns(g)[0][m] for m in w[k:])
                if z[24:]!=b or play(z,v) not in frames:
                    raise ValueError('donor transport')
                entry=(len(v),v,si,ri,k,g)
                old=donors[b].get(z)
                if old is None or entry<old:donors[b][z]=entry
    prepared=time.perf_counter()
    found={};pairs=0;matched=0;alignment_count=0;max_ties=0;reduced_hits=0
    for u,(si,ri) in prefixes.items():
        # Only the body is used to choose the transporter.
        y=play(bytes(24)+body,u)
        b,ts=canon.min_body(y[24:])
        if b not in donors:continue
        matched+=1
        alignment_count+=len(ts)
        max_ties=max(max_ties,len(ts))
        back=play(identity,undo(u))
        for g in ts:
            for z,(n,v,di,dr,dk,dg) in donors[b].items():
                pairs+=1
                if pairs>a.pair_limit:raise ValueError('pair limit')
                if len(u)+n>23+a.slack:continue
                raw=u+tuple(turns(g)[1][m] for m in v)
                w=reduce_prefix(raw)
                if len(w)>23:continue
                reduced_hits+=len(raw)>23
                x=step(apply(z,invs[g]),back)
                if x[24:]!=body:raise ValueError('target body')
                value=(len(w),w,si,ri,len(u),di,dr,dk,g,dg)
                if x not in found or value<found[x]:found[x]=value
    joined=time.perf_counter()
    with DualVerifier(3,reverse_physical=True) as dual:
        for x,(_,w,*_) in found.items():dual.add(x,w)
        dual.verify()
    verified=time.perf_counter()
    remaining=None
    if a.remaining:
        remaining={bytes.fromhex(l.split()[1]) for l in a.remaining.read_text().splitlines()}
        if any(x[24:]!=body for x in remaining):raise ValueError('remaining body')
    novel=set(found)-known
    with gzip.open(out,'xt') as f:
        for x in sorted(novel):
            _,w,si,ri,k,di,dr,dk,g,dg=found[x]
            f.write(f'{x.hex()}\t{"".join(format(m,"x") for m in w)}\t'
                    f'{si}\t{ri}\t{k}\t{di}\t{dr}\t{dk}\t{g}\t{dg}\n')
    result=dict(scope='Shared prefix and suffix banks with commuting reduction, all body transporters. '
                      'Positive-only, bounded archived sources.',
                source_rows=[len(s) for s in sources],cuts=cuts,
                unique_prefixes=len(prefixes),donor_bodies=len(donors),
                matched_prefixes=matched,alignments=alignment_count,max_alignments=max_ties,candidate_pairs=pairs,
                slack=a.slack,over_budget_reduced_hits=reduced_hits,joined=len(found),
                known=len(set(found)&known),novel=len(novel),
                remaining_hits=[x.hex() for x in sorted(novel&remaining)] if remaining is not None else None,
                seconds=dict(prepare=prepared-t,join=joined-prepared,
                             dual_verify=verified-joined,total=time.perf_counter()-t),
                target_sha256=hashlib.sha256(a.target.read_bytes()).hexdigest(),
                donor_sha256=[dict(words=hashlib.sha256((d/'words.tsv').read_bytes()).hexdigest(),
                                   selection=hashlib.sha256((d/'selection.json').read_bytes()).hexdigest())
                              for d in a.donors],
                remaining_sha256=hashlib.sha256(a.remaining.read_bytes()).hexdigest() if a.remaining else None,
                evidence_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    with a.report.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
