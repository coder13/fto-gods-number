"""Measure pooled full-body overlap against explicitly named complete inventories."""
import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

from global_checker_pooled_schedule import ROOT,digest
from model import group_actions,require

def run(report):
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    @cache
    def canonical(body):
        require(len(body)==36,'body size')
        return min(bytes(c[body[j-24]] for j in p[24:]) for p,c in actions)
    base=ROOT/'lower/h200/results'
    files=[base/f'global-{name}-completed.tsv' for name in
           ('ring','gaps','inverse','refresh','return')]
    files.append(base/'family-wave/seams-additional.txt')
    manifest=ROOT/'upper/construct23/residual23/local-bundle-manifest.json'
    sources=[]
    for f in files:
        raw=f.read_bytes()
        bodies=[bytes.fromhex(line.split()[0]) for line in raw.decode().splitlines()]
        sources.append((str(f.relative_to(ROOT)),digest(raw),bodies))
    raw=manifest.read_bytes()
    sources.append((str(manifest.relative_to(ROOT)),digest(raw),
        [bytes.fromhex(v['body']) for v in json.loads(raw).values()]))
    prior=set(); inputs=[]
    for name,h,bodies in sources:
        keys={canonical(b) for b in bodies}
        inputs.append(dict(source=name,sha256=h,rows=len(bodies),
                           distinct=len(keys),new=len(keys-prior)))
        prior.update(keys)
    r=json.loads(report.read_text())
    pooled={}
    for row in r['bodies']:
        b=bytes.fromhex(row['body'])
        require(canonical(b)==b and b not in pooled,'pooled canonical body')
        pooled[b]=row
    overlap=set(pooled)&prior
    fresh=set(pooled)-prior
    def mass(keys):
        return dict(bodies=len(keys),targets=sum(pooled[b]['targets'] for b in keys),
            raw_framed_mass=sum(pooled[b]['raw_framed_mass'] for b in keys),
            free_targets=sum(pooled[b]['targets'] for b in keys if not pooled[b]['nonfree']),
            nonfree_targets=sum(pooled[b]['targets'] for b in keys if pooled[b]['nonfree']))
    return dict(report_sha256=digest(report.read_bytes()),sources=inputs,
        prior_bodies=len(prior),pooled_overlap=mass(overlap),pooled_additional=mass(fresh),
        overlap_bodies=sorted(b.hex() for b in overlap),
        scope='Exact body-orbit overlap with the listed complete-family inventories only. '
              'Partial-state inventories and other certificates are not included.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('report',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--check',action='store_true');a=p.parse_args()
    r=run(a.report)
    if a.check:require(json.loads(a.output.read_text())==r,'overlap report')
    else:
        with a.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('sources','overlap_bodies')},indent=2))
