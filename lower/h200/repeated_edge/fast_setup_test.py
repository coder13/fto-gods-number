"""Compare exact prepared rows for all frozen jobs."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import producer as R
from fast_setup import setup_job


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    t=time.perf_counter()
    bodies=[R.bodies(bytes.fromhex(key),20261231+i)
            for i,(_,_,_,key) in enumerate(R.PAIRS)]
    body_s=time.perf_counter()-t
    times={};digests=[]
    for mode in ('reference','fast','fast-repeat','reference-repeat'):
        fn=R.setup_job if mode.startswith('reference') else setup_job
        t=time.perf_counter();h=hashlib.sha256()
        for (_,jobs,_,_),bs in zip(R.PAIRS,bodies,strict=True):
            for j in jobs:
                face,trans,targets,rows,edge,trit=fn(j,bs)
                h.update(bytes([face,trit])+trans.to_bytes(2,'little')+edge)
                for (i,b),row in zip(targets,rows,strict=True):
                    h.update(i.to_bytes(2,'little')+b+row)
        times[mode]=time.perf_counter()-t;digests.append(h.hexdigest())
    if len(set(digests))!=1:raise ValueError('prepared row mismatch')
    report=dict(scope='All 96 frozen jobs, all prepared rows and transporters. '
                      'CPU only, timings include digesting results.',
                body_generation_seconds=body_s,seconds=times,sha256=digests[0])
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
