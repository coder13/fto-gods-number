"""Bridge a bounded raw target set to an indexed, cross-body solution bank."""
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
from global_checker_index_residual import GAPS
from global_checker_index_trace_next import reduce_prefix
from inverse_six_test import conjugate
from model import corner_tree, frames, group_actions, moves, play, step


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bank',type=Path);p.add_argument('remaining',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--depth',type=int,default=4)
    p.add_argument('--native',action='store_true')
    p.add_argument('--node-limit',type=int,default=100000000)
    p.add_argument('--probe-limit',type=int,default=5000000)
    a=p.parse_args()
    if a.output.exists() or not 1<=a.depth<=9:p.error('fresh output and depth 1..6 required')
    start=time.perf_counter()
    known={}
    with gzip.open(a.bank,'rt') as f:
        for line in f:
            r,i,w=line.split();key=int(r),int(i)
            if key in known:raise ValueError('duplicate bank row')
            known[key]=tuple(int(c,16) for c in w)
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    for (r,i),w in known.items():
        if len(w)>23 or play(corners[i]+bodies[r],w) not in frames:raise ValueError('source')
    acts=group_actions()
    invs=[(inverse(p),inverse(c)) for p,c in acts]
    action_index={op:g for g,op in enumerate(acts)}
    def apply(x,op):
        p,c=op
        return step(c,step(x,p))
    @lru_cache(None)
    def backturn(g):
        return inverse(bytes(conjugate(acts[g][0])))
    images=defaultdict(list)
    for r,b in enumerate(bodies):
        for g,op in enumerate(acts):
            image=apply(bytes(24)+b,op)[24:]
            images[image].append((r,action_index[invs[g]]))
    pending={int(i):bytes.fromhex(x) for i,x in (l.split() for l in a.remaining.read_text().splitlines())}
    if len(pending)!=len(set(pending.values())) or len({x[24:] for x in pending.values()})!=1:
        raise ValueError('pending')
    body=next(iter(pending.values()))[24:]
    routes=[];nodes=0
    def walk(path,y):
        nonlocal nodes
        nodes+=1
        if path and y[24:] in images:routes.append((path,images[y[24:]]))
        if len(path)==a.depth:return
        for m in range(16):
            if path and path[-1]%8==m%8:continue
            walk(path+(m,),step(y,moves[m]))
    if a.native:
        from native_body_paths import enumerate_paths
        paths,scan=enumerate_paths(body,images,a.depth,a.node_limit)
        nodes=scan['nodes']
        for path in paths:
            y=play(bytes(24)+body,path)[24:]
            if y not in images:raise ValueError('native route')
            routes.append((path,images[y]))
    else:
        walk((),bytes(24)+body)
        scan=None
    if sum(len(ts) for _,ts in routes)*len(pending)>a.probe_limit:
        raise ValueError('probe limit exceeded')
    prep=time.perf_counter();offers={};probes=0;over=0;source_hits=0
    for i,x in sorted(pending.items()):
        for path,transforms in routes:
            y=play(x,path)
            for r,g in transforms:
                z=apply(y,acts[g]);probes+=1
                key=r,ci[z[:24]]
                if key not in known:continue
                source_hits+=1
                raw=path+tuple(backturn(g)[m] for m in known[key])
                w=reduce_prefix(raw)
                if len(w)>23:continue
                if play(x,w) not in frames:raise ValueError('reduced solution')
                over+=len(raw)>23
                offer=(len(w),w,path,r,key[1],g)
                if i not in offers or offer<offers[i]:offers[i]=offer
    with DualVerifier(3,reverse_physical=True) as dual:
        for i,(_,w,*_) in offers.items():dual.add(pending[i],w)
        dual.verify()
    a.output.mkdir(parents=True,exist_ok=False)
    raw=''.join(f'{i}\t{"".join(format(m,"x") for m in w)}\t{"".join(format(m,"x") for m in path)}\t{r}\t{j}\t{g}\n'
                for i,(_,w,path,r,j,g) in sorted(offers.items())).encode()
    (a.output/'offers.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    report=dict(scope='Positive-only bridge into indexed known gap witnesses; '
                      'not an exhaustive depth-23 search or global certificate.',
        index_sha256=sha(GAPS),bank_sha256=sha(a.bank),
        remaining_sha256=sha(a.remaining),depth=a.depth,known=len(known),bodies=len(bodies),
        pending=len(pending),path_nodes=nodes,native_scan=scan,body_routes=len(routes),probes=probes,source_hits=source_hits,
        over_budget_reduced_hits=over,solved=len(offers),remaining=len(pending)-len(offers),
        offers_sha256=hashlib.sha256(raw).hexdigest(),prepare_seconds=prep-start,
        total_seconds=time.perf_counter()-start)
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
