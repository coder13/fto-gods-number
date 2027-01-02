"""Positive and negative controls for the indexed bridge transporter."""
import argparse
from collections import defaultdict
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path

from cross_body_splice import inverse
from dual_replay import DualVerifier
from global_checker_index_residual import GAPS
from global_checker_index_trace_next import reduce_prefix
from inverse_six_test import conjugate
from model import corner_tree, frames, group_actions, play, step, undo


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('bank',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    corners=sorted(corner_tree());acts=group_actions()
    invs=[(inverse(p),inverse(c)) for p,c in acts]
    action_index={op:g for g,op in enumerate(acts)}
    def apply(x,op):
        p,c=op
        return step(c,step(x,p))
    @lru_cache(None)
    def turns(g):
        f=conjugate(acts[g][0])
        return f,inverse(bytes(f))
    images=defaultdict(list)
    for r,b in enumerate(bodies):
        for g,op in enumerate(acts):images[apply(bytes(24)+b,op)[24:]].append((r,action_index[invs[g]]))
    with gzip.open(a.bank,'rt') as f:rows=[l.split() for l in f]
    count=0
    with DualVerifier(3,reverse_physical=True) as dual:
        for r,i,w in rows[::max(1,len(rows)//128)]:
            x=corners[int(i)]+bodies[int(r)];w=tuple(int(m,16) for m in w)
            if not w:continue
            g=(count*137)%len(acts)
            original=apply(x,invs[g])
            sol=tuple(turns(g)[1][m] for m in w)
            m=sol[0]^8
            target=play(original,undo((m,)))
            # The bridge reaches original; the index must contain its inverse image.
            y=play(target,(m,))
            if (int(r),g) not in images[y[24:]] or apply(y,acts[g])!=x:
                raise ValueError('route')
            recovered=reduce_prefix((m,)+sol)
            if len(recovered)>23 or play(target,recovered) not in frames:
                raise ValueError('reduction')
            dual.add(target,recovered);count+=1
        dual.verify()
    # A body differing in multiplicity cannot occur in the indexed orbit.
    if bytes(36) in images:raise ValueError('negative control')
    report=dict(positive_transported_controls=count,negative_controls=1,
                bank_sha256=hashlib.sha256(a.bank.read_bytes()).hexdigest(),
                index_sha256=hashlib.sha256(GAPS.read_bytes()).hexdigest())
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
