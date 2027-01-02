"""Splice archived solutions at symmetry-equivalent physical meeting bodies.

This is a positive-only experiment. A single body-minimizing transporter is
used for each meeting. Other stabilizer choices are not enumerated.
"""
import argparse
from collections import defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import time

from dual_replay import DualVerifier
from edge_first_canonical import BodyCached
from inverse_six_test import conjugate
from model import frames, group_actions, moves, play, step, undo


def inverse(p):
    out=bytearray(len(p))
    for i,j in enumerate(p):out[j]=i
    return bytes(out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('report',type=Path)
    p.add_argument('--train-mod',type=int,default=4)
    p.add_argument('--cuts',type=int,nargs='+',default=[8,11,14])
    p.add_argument('--pair-limit',type=int,default=2000000)
    a=p.parse_args()
    evidence=a.report.with_suffix('.tsv.gz')
    if (a.report.exists() or evidence.exists() or a.train_mod<2 or
        a.pair_limit<1 or not all(0<=k<=23 for k in a.cuts)):
        p.error('fresh output and valid bounds required')
    start=time.perf_counter()
    with gzip.open(a.ledger,'rt') as f:
        rows=[]
        for line in f:
            h,raw,w=line.split()
            x=bytes.fromhex(raw)
            w=tuple(int(c,16) for c in w) if w!='-' else ()
            if (len(x)!=60 or hashlib.sha256(x).hexdigest()!=h or len(w)>23
                or play(x,w) not in frames):
                raise ValueError('invalid source')
            rows.append((x,w))
    original={x for x,_ in rows}
    if len(original)!=len(rows) or len({x[24:] for x in original})!=1:
        raise ValueError('expected distinct states of one body')
    train=[(x,w) for x,w in rows if int.from_bytes(hashlib.sha256(x).digest()[:8],
                                                   'little')%a.train_mod==0]
    train_set={x for x,_ in train};holdout=original-train_set
    actions=group_actions()
    inverses=[(inverse(p),inverse(c)) for p,c in actions]
    canon=BodyCached()
    @lru_cache(maxsize=None)
    def turn_map(i):
        forward=conjugate(actions[i][0])
        return forward,inverse(bytes(forward))
    def act(x,i):
        p,c=actions[i]
        return step(c,step(x,p))
    def unact(x,i):
        p,c=inverses[i]
        return step(c,step(x,p))
    found={};reports=[];total_pairs=0
    for cut in sorted(set(a.cuts)):
        groups=defaultdict(list)
        for source,(x,w) in enumerate(train):
            if len(w)<cut:continue
            y=play(x,w[:cut])
            body,ties=canon.min_body(y[24:])
            g=ties[0]
            z=act(y,g)
            if z[24:]!=body:raise ValueError('body transporter')
            v=tuple(turn_map(g)[0][m] for m in w[cut:])
            if play(z,v) not in frames:raise ValueError('transported suffix')
            groups[body].append((w[:cut],g,z,v,source))
        pairs=0; multi=0; before=len(found)
        for items in groups.values():
            prefixes={}
            donors={}
            for u,g,z,v,source in items:
                prefixes.setdefault((u,g),source)
                if z not in donors or (len(v),v)<(len(donors[z][0]),donors[z][0]):
                    donors[z]=(v,source)
            pairs+=len(prefixes)*len(donors)
            total_pairs+=len(prefixes)*len(donors)
            if total_pairs>a.pair_limit:raise ValueError('pair limit exceeded')
            if len(prefixes)>1 and len(donors)>1:multi+=1
            for (u,g),source in prefixes.items():
                back=play(__import__('model').identity,undo(u))
                reverse_turn=turn_map(g)[1]
                for z,(v,donor) in donors.items():
                    if len(u)+len(v)>23:continue
                    y=unact(z,g)
                    x=step(y,back)
                    if x[24:]!=rows[0][0][24:]:
                        raise ValueError('target body mismatch')
                    w=u+tuple(reverse_turn[m] for m in v)
                    candidate=(len(w),w,cut,source,donor,g)
                    if x not in found or candidate<found[x]:found[x]=candidate
        reports.append(dict(cut=cut,groups=len(groups),multi_groups=multi,
                            pairs=pairs,additional_states=len(found)-before))
    joined=time.perf_counter()
    with DualVerifier(3,reverse_physical=True) as dual:
        for x,(_,w,*_) in found.items():dual.add(x,w)
        dual.verify()
    verified=time.perf_counter()
    # Only new-to-training outputs are exported, with reproducible provenance.
    with gzip.open(evidence,'xt') as f:
        for x,(_,w,cut,source,donor,g) in sorted(found.items()):
            if x in train_set:continue
            f.write(f'{x.hex()}\t{"".join(format(m,"x") for m in w)}\t{cut}\t{source}\t{donor}\t{g}\n')
    report=dict(scope='Fixed-body archived sources, one canonical transporter per meeting. '
                      'Positive-only; no full-census coverage credit.',
                input_sha256=hashlib.sha256(a.ledger.read_bytes()).hexdigest(),
                rows=len(rows),train=len(train),holdout=len(holdout),joined=len(found),
                train_recovered=len(set(found)&train_set),
                holdout_recovered=len(set(found)&holdout),
                novel_vs_entire_ledger=len(set(found)-original),
                candidate_pairs=total_pairs,cuts=reports,
                seconds=dict(join=joined-start,dual_verify=verified-joined,
                             total=time.perf_counter()-start),
                evidence_sha256=hashlib.sha256(evidence.read_bytes()).hexdigest())
    with a.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k!='cuts'},indent=2))
if __name__=='__main__':main()
