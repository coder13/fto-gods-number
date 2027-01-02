"""Reconcile a frozen cross-body witness set with a raw target residual list."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from extend23 import check
from model import corner_tree, frames, play, require


def digest(b): return sha256(b).hexdigest()


def reconcile(witnesses, remaining, also=()):
    raw=witnesses.read_bytes()
    residual=remaining.read_bytes()
    lines=gzip.decompress(raw).decode().splitlines()
    pending={}
    for line in residual.decode().splitlines():
        i,x=line.split()
        s=bytes.fromhex(x)
        require(len(s)==60 and s not in pending,'residual identity')
        pending[s]=int(i)
    seen={}
    extra=[]
    for path in (witnesses,*also):
        data=raw if path==witnesses else path.read_bytes()
        local=set()
        for line in gzip.decompress(data).decode().splitlines():
            x,w,*_=line.split()
            s=bytes.fromhex(x)
            v=tuple(int(c,16) for c in w)
            require(len(s)==60 and s not in local and len(v)<=23 and play(s,v) in frames,
                    'witness identity')
            check(s,v)
            local.add(s)
            if s not in seen or (len(w),w)<(len(seen[s]),seen[s]):seen[s]=w
        if path!=witnesses:
            extra.append(dict(sha256=digest(data),rows=len(local)))
    bodies={s[24:] for s in pending}
    require(len(bodies)==1,'residual must describe one body')
    body=next(iter(bodies))
    corners=corner_tree()
    require(all(s[24:]==body and s[:24] in corners for s in seen),
            'witness outside residual body domain')
    matched=sorted(seen.keys() & pending.keys())
    report=dict(witness_sha256=digest(raw),remaining_sha256=digest(residual),
                verified=len(seen),already_outside_residual=len(seen)-len(matched),
                remaining_before=len(pending),new_raw_targets=len(matched),
                remaining_after=len(pending)-len(matched),
                matches=[dict(index=pending[s],state=s.hex(),solution=seen[s]) for s in matched],
                scope='Exact raw-state intersection with the supplied residual snapshot. '
                      'Other historical inventories and symmetry-equivalent targets are not counted.')
    if also: report['additional_sources']=extra
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('witnesses',type=Path);p.add_argument('remaining',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--lean',type=Path)
    p.add_argument('--also',type=Path,action='append',default=[])
    a=p.parse_args()
    report=reconcile(a.witnesses,a.remaining,a.also)
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    if a.lean:
        from global_checker_body_trial_lean import render
        roots={bytes.fromhex(r['state']):(bytes.fromhex(r['state']),
               tuple(int(c,16) for c in r['solution'])) for r in report['matches']}
        with a.lean.open('x') as f:f.write(render(roots,'IndexedCrossBodyTwo'))
    print(json.dumps(report,indent=2))
