"""Compare exact native fixture generation with Python on frozen real pairs."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
from time import perf_counter
import producer as R
from native_body_shuffle import NativeBodies

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    cases=[(bytes.fromhex(row[3]),20261231+i) for i,row in enumerate(R.PAIRS)]
    # Check seeds around MT seeding boundaries as well as all real inputs.
    extra=[(cases[0][0],s) for s in (0,1,2**31,2**32-1)]
    start=perf_counter()
    with NativeBodies() as native:
        setup=perf_counter()-start
        reference=[R.bodies(e,s) for e,s in cases+extra]
        for (e,s),expected in zip(cases+extra,reference):
            if native(e,s)!=expected:raise ValueError(('body mismatch',s))
        digest=hashlib.sha256(b''.join(b''.join(x) for x in reference[:len(cases)])).hexdigest()
        runs=[]
        for order in [('python','native'),('native','python'),('python','native')]:
            for label in order:
                fn=R.bodies if label=='python' else native
                t=perf_counter()
                actual=[fn(e,s) for e,s in cases]
                elapsed=perf_counter()-t
                if actual!=reference[:len(cases)]:raise ValueError('timed mismatch')
                runs.append(dict(variant=label,seconds=elapsed))
    result=dict(scope='Exact fixture generation only, no GPU or search coverage. Compilation excluded from warm timings.',
                pairs=len(cases),extra_seed_controls=len(extra),bodies_per_pair=4096,
                output_sha256=digest,setup_seconds=setup,runs=runs,
                median_seconds={v:median(r['seconds'] for r in runs if r['variant']==v)
                                for v in ('python','native')})
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result['median_seconds']))
if __name__=='__main__':main()
