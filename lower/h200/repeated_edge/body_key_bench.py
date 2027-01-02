"""Measure exact key caching when many corner actions share a body."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import time

from edge_first_canonical import BodyCached, EdgeFirst, reference
from model import corner_tree, solved
import producer as R


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    corners=sorted(corner_tree())
    # Body-preserving corner words exist for every member of corner_tree.
    bodies=[solved[24:]]+[R.bodies(bytes.fromhex(R.PAIRS[i][3]),20261231+i)[0]
                            for i in (0,1,38)]
    states=[c+b for b in bodies for c in corners]
    rng=Random(20270101)
    sample=rng.sample(range(len(states)),128)
    expected=[reference(states[i]) for i in sample]
    runs={}
    baseline=None
    for name,cls in (('edge1',EdgeFirst),('body1',BodyCached),
                     ('body2',BodyCached),('edge2',EdgeFirst)):
        impl=cls()
        t=time.perf_counter()
        values=[impl.key(s) for s in states]
        seconds=time.perf_counter()-t
        if [values[i] for i in sample]!=expected:
            raise ValueError('reference sample mismatch')
        if baseline is None:baseline=values
        elif values!=baseline:raise ValueError('full key mismatch')
        runs[name]=dict(seconds=seconds,edge_cache=impl.min_edge.cache_info()._asdict())
        if isinstance(impl,BodyCached):
            runs[name]['body_cache']=impl.min_body.cache_info()._asdict()
    report=dict(scope='Four fixed bodies, all 11,520 corner actions each. '
                      'Full edge-first vs body-cache equality, 128 reference controls. '
                      'CPU key computation only, excludes body generation.',
                states=len(states),runs=runs,
                key_sha256=hashlib.sha256(b''.join(x[0] for x in baseline)).hexdigest())
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
