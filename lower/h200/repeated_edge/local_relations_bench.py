"""Measure optional full-site substitution filters on a fixed body scan."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from global_checker_index_residual import GAPS
from model import group_actions, play, solved, step
from native_body_paths import enumerate_paths


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    d=Path(__file__).parent
    rules=[d/'local-relations-five.tsv',d/'local-relations-six.tsv']
    rng=Random(20270101)
    targets={play(solved,tuple(rng.randrange(16) for _ in range(6)))[24:] for _ in range(300)}
    plain,_=enumerate_paths(solved[24:],targets,6,10000000)
    filtered,_=enumerate_paths(solved[24:],targets,6,10000000,rule_files=rules)
    def endpoints(paths):return {play(solved,w)[24:] for w in paths}|({solved[24:]}&targets)
    if endpoints(plain)!=endpoints(filtered):raise ValueError('positive endpoint control')
    root=bytes.fromhex((d/'indexed-trace-remaining.tsv').read_text().split()[1])[24:]
    actions=group_actions()
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.read_text().splitlines()]
    images={bytes(c[b[j-24]] for j in p[24:]) for b in bodies for p,c in actions}
    runs=[];matches=[]
    for name,files in (('plain1',()),('filtered1',rules),('filtered2',rules),('plain2',())):
        start=time.perf_counter()
        paths,stats=enumerate_paths(root,images,7,100000000,rule_files=files)
        matches.append({play(bytes(24)+root,w)[24:] for w in paths})
        runs.append(dict(name=name,seconds=time.perf_counter()-start,**stats))
    if any(x!=matches[0] for x in matches):raise ValueError('scan endpoint mismatch')
    r=dict(scope='Local CPU depth-seven body scan. Setup includes rule validation and '
                 'native compilation. No GPU speedup inferred.',
           positive_control_targets=len(targets),positive_control_recovered=len(endpoints(plain)),
           image_count=len(images),runs=runs,
           rule_sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in rules])
    a.output.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
