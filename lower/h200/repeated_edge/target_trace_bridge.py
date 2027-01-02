"""Bounded trace-aware bridge into a frozen same-body solution bank."""
import argparse
from collections import defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import time

from cross_body_splice import inverse
from dual_replay import DualVerifier
from global_checker_index_trace_next import reduce_prefix
from inverse_six_test import conjugate
from model import frames, group_actions, moves, play, step
from neighbor_seeds import COMMUTES


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_bank(p):
    bank={}
    with gzip.open(p,'rt') as f:
        for line in f:
            x,w=line.split()
            x=bytes.fromhex(x);w=tuple(int(c,16) for c in w) if w!='-' else ()
            if len(x)!=60 or len(w)>23 or play(x,w) not in frames or x in bank:
                raise ValueError('bank')
            bank[x]=w
    return bank


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bank',type=Path);p.add_argument('remaining',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--depth',type=int,default=4)
    a=p.parse_args()
    if a.output.exists() or not 1<=a.depth<=4:p.error('fresh output and depth 1..4 required')
    start=time.perf_counter();bank=read_bank(a.bank)
    pending={bytes.fromhex(x):int(i) for i,x in (l.split() for l in a.remaining.read_text().splitlines())}
    bodies={x[24:] for x in pending}
    if len(bodies)!=1 or any(x[24:] not in bodies for x in bank):raise ValueError('body')
    body=next(iter(bodies));acts=group_actions()
    images=defaultdict(list)
    for g,(p,c) in enumerate(acts):
        b=step(c,step(bytes(24)+body,p))[24:]
        images[b].append((inverse(p),inverse(c),g))
    @lru_cache(None)
    def rename(g):
        return conjugate(acts[g][0])
    # For each path, find all symmetries returning the body to the bank.
    # Corner values are irrelevant to this filter.
    routes=[]
    def walk(path,y):
        if path and y[24:] in images:
            routes.append((path,images[y[24:]]))
        if len(path)==a.depth:return
        for m in range(16):
            if path and path[-1]%8==m%8:continue
            walk(path+(m,),step(y,moves[m]))
    walk((),bytes(24)+body)
    prepared=time.perf_counter();offers={};probes=0;reduced=0
    for x,i in sorted(pending.items()):
        for path,transforms in routes:
            y=play(x,path)
            for p,c,g in transforms:
                z=step(c,step(y,p));probes+=1
                if z not in bank:continue
                # g maps the reached state to the bank state.
                invmap=inverse(bytes(rename(g)))
                raw=path+tuple(invmap[m] for m in bank[z])
                if len(raw)>23+a.depth:raise ValueError('length')
                w=reduce_prefix(raw)
                if len(w)>23:continue
                if play(x,w) not in frames:raise ValueError('reduction replay')
                reduced+=len(raw)>23
                candidate=(len(w),w,path,g,z.hex())
                if i not in offers or candidate<offers[i]:offers[i]=candidate
    with DualVerifier(3,reverse_physical=True) as dual:
        by_id={i:x for x,i in pending.items()}
        for i,(_,w,*_) in offers.items():dual.add(by_id[i],w)
        dual.verify()
    end=time.perf_counter();a.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for i,(_,w,path,g,z) in sorted(offers.items()):
        rows.append(f'{i}\t{"".join(format(m,"x") for m in w)}\t{"".join(format(m,"x") for m in path)}\t{g}\t{z}\n')
    raw=''.join(rows).encode()
    (a.output/'offers.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    r=dict(scope='Bounded positive-only same-body bridge. No negative or global credit.',
           bank_sha256=sha(a.bank),remaining_sha256=sha(a.remaining),depth=a.depth,
           bank=len(bank),pending=len(pending),body_routes=len(routes),probes=probes,
           over_budget_reduced_hits=reduced,solved=len(offers),
           remaining=len(pending)-len(offers),offers_sha256=hashlib.sha256(raw).hexdigest(),
           prepare_seconds=prepared-start,total_seconds=end-start)
    (a.output/'report.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
