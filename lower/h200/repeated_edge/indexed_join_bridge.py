"""Join two bounded body paths, reconstruct full states and replay positives."""
import argparse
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
from model import corner_tree, frames, group_actions, play, step, undo
from native_body_join import join

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bank',type=Path);p.add_argument('remaining',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--forward',type=int,default=4)
    p.add_argument('--reverse',type=int,default=5)
    p.add_argument('--match-limit',type=int,default=1000000)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    start=time.perf_counter()
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    known={}
    with gzip.open(a.bank,'rt') as f:
        for l in f:
            r,i,w=l.split();key=int(r),int(i)
            w=tuple(int(c,16) for c in w)
            if key in known or len(w)>23 or play(corners[key[1]]+bodies[key[0]],w) not in frames:
                raise ValueError('bank')
            known[key]=w
    pending={int(i):bytes.fromhex(x) for i,x in (l.split() for l in a.remaining.read_text().splitlines())}
    if not pending or len({x[24:] for x in pending.values()})!=1:raise ValueError('pending')
    body=next(iter(pending.values()))[24:];acts=group_actions()
    def apply(x,g):
        p,c=acts[g]
        return step(c,step(x,p))
    @lru_cache(None)
    def back(g):return inverse(bytes(conjugate(acts[g][0])))
    routes,stats=join(body,bodies,a.forward,a.reverse,a.match_limit)
    offers={};exact=0;source_hits=0
    for r,u,g,v in routes:
        # A 64-bit hash match is only a candidate.
        if apply(play(bytes(24)+body,u),g)[24:]!=play(bytes(24)+bodies[r],v)[24:]:
            continue
        exact+=1
        for i,x in pending.items():
            y=play(apply(play(x,u),g),undo(v))
            key=r,ci[y[:24]]
            if y[24:]!=bodies[r] or key not in known:continue
            source_hits+=1
            raw=u+tuple(back(g)[m] for m in tuple(undo(v))+known[key])
            w=reduce_prefix(raw)
            if len(w)>23:continue
            if play(x,w) not in frames:raise ValueError('reconstruction')
            offer=(len(w),w,r,u,g,v,key[1])
            if i not in offers or offer<offers[i]:offers[i]=offer
    with DualVerifier(3,reverse_physical=True) as dual:
        for i,(_,w,*_) in offers.items():dual.add(pending[i],w)
        dual.verify()
    a.output.mkdir(parents=True,exist_ok=False)
    raw=''.join(f'{i}\t{"".join(format(m,"x") for m in w)}\t{r}\t'
                f'{"".join(format(m,"x") for m in u) or "-"}\t{g}\t'
                f'{"".join(format(m,"x") for m in v) or "-"}\t{j}\n'
                for i,(_,w,r,u,g,v,j) in sorted(offers.items())).encode()
    (a.output/'offers.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    report=dict(scope='Bounded positive-only indexed body join. Hash hits are checked '
                      'against full projected bodies and solutions dual-replayed.',
        bank_sha256=sha(a.bank),remaining_sha256=sha(a.remaining),index_sha256=sha(GAPS),
        forward=a.forward,reverse=a.reverse,pending=len(pending),indexed_bodies=len(bodies),
        known=len(known),native=stats,exact_body_routes=exact,source_hits=source_hits,
        solved=len(offers),remaining=len(pending)-len(offers),
        offers_sha256=hashlib.sha256(raw).hexdigest(),total_seconds=time.perf_counter()-start)
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
