"""Propagate verified region witnesses through a bounded move ball."""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
from time import perf_counter

from extend23 import check, rename
from global_checker_region_ingest import Region
from global_checker_target_ownership import Canonical
from model import frames, play, require, undo


def expand(region,solutions,max_radius=2):
    can=Canonical();best={};counts=Counter();start=perf_counter()
    require(0<=max_radius<=2,'bounded radius')
    with solutions.open() as f:
        for line in f:
            key,raw,word=line.rstrip('\n').split('\t')
            state=bytes.fromhex(raw);w=tuple(int(c,16) for c in word)
            require(sha256(state).hexdigest()==key and len(w)<=23,'seed identity')
            check(state,w)
            frontier=[()]
            for depth in range(min(max_radius,23-len(w))+1):
                next_frontier=[]
                for path in frontier:
                    y=play(state,path)
                    k,g=can.key(y)
                    v=tuple(rename(can.group[g][0],tuple(undo(path))+w))
                    require(len(v)<=23 and play(k,v) in frames,
                            'transported neighbor')
                    counts[depth]+=1
                    candidate=(len(v),v,key,path,g)
                    if k not in best or candidate<best[k]:best[k]=candidate
                    if depth<min(max_radius,23-len(w)):
                        next_frontier.extend(path+(m,) for m in range(16))
                frontier=next_frontier
    inside={};outside={}
    for state,v in best.items():
        check(state,v[1])
        (inside if state[24:] in region.body_ids else outside)[state]=v
    return inside,outside,counts,perf_counter()-start


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('solutions',type=Path)
    p.add_argument('output',type=Path);p.add_argument('--radius',type=int,default=2)
    a=p.parse_args();region=Region(a.region)
    inside,outside,counts,seconds=expand(region,a.solutions,a.radius)
    a.output.mkdir(parents=True,exist_ok=False)
    for label,items in [('inside',inside),('outside',outside)]:
        rows=[];proof=[]
        for s,(n,w,key,path,g) in sorted(items.items()):
            word=''.join(format(m,'x') for m in w)
            rows.append('\t'.join((sha256(s).hexdigest(),s.hex(),word))+'\n')
            proof.append('\t'.join((sha256(s).hexdigest(),key,
                                    ''.join(format(m,'x') for m in path),str(g)))+'\n')
        (a.output/f'{label}-solutions.tsv.gz').write_bytes(gzip.compress(''.join(rows).encode(),mtime=0))
        (a.output/f'{label}-provenance.tsv.gz').write_bytes(gzip.compress(''.join(proof).encode(),mtime=0))
    report=dict(radius=a.radius,generated_by_depth=dict(sorted(counts.items())),
                inside=len(inside),outside=len(outside),unique=len(inside)+len(outside),
                seconds=seconds,scope='Full symmetry classes from supplied seeds only; historical global overlap unknown.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
