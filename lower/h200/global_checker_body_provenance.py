"""Check every scheduled key against its source corner and symmetry."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
from global_checker_target_schedule import load_edges
from global_checker_target_shards import body_at
from inverse_six_test import conjugate
from model import corner_tree, group_actions, play, frames

ROOT=Path(__file__).resolve().parents[2]
UPPER=ROOT/'upper'
PILOT=UPPER/'construct23/body_pilot/two-entry-seven'

def main(folder,edge_index,lean_export):
    actions=group_actions()
    native={pair:i for i,pair in enumerate(actions)}
    mapped={}
    for line in lean_export.read_text().splitlines():
        r,c,p,q=line.split()
        pair=bytes(map(int,p.split(','))),bytes(map(int,q.split(',')))
        if pair not in native:raise ValueError('unknown Lean action')
        mapped[native[pair]]=(int(r),int(c))
    if len(mapped)!=576 or len(set(mapped.values()))!=576:
        raise ValueError('action bijection')
    sys.path.insert(0,str(UPPER))
    from corner_rows import all_corners
    corners=sorted(corner_tree())
    if corners!=all_corners():raise ValueError('corner ordering')
    edges=load_edges(edge_index)
    sources={}
    for p in PILOT.iterdir():
        if not p.is_dir() or not p.name.isdigit():continue
        body=bytes.fromhex(json.loads((p/'selection.json').read_text())['selected_body'])
        basefile=p/'lean'/f'TwoEntryBody{p.name}Base.lean.gz'
        base=gzip.decompress(basefile.read_bytes()).decode()
        match=re.search(r'def base : State := readSite 0x([0-9a-f]+)',base)
        if not match or int(match[1],16).to_bytes(60,'little')[24:]!=body:
            raise ValueError('Lean source body')
        words=dict(l.split() for l in (p/'words.tsv').read_text().splitlines())
        sources[int(p.name)]=(body,words)
    renames=[conjugate(p) for p,_ in actions]
    n=0;seen=set()
    with gzip.open(folder/'provenance.tsv.gz','rt') as prov, gzip.open(folder/'solutions.tsv.gz','rt') as sol:
        for a,b in zip(prov,sol,strict=True):
            e,r,c,src,idx,g=map(int,a.split())
            ee,rr,cc,w=b.split()
            if (e,r,c)!=tuple(map(int,(ee,rr,cc))):raise ValueError('key mismatch')
            if (e,r,c) in seen:raise ValueError('duplicate')
            seen.add((e,r,c))
            body,words=sources[src]
            state=corners[idx]+body
            p,q=actions[g]
            image=bytes(state[j] for j in p).translate(q+bytes(196))
            target=corners[c]+body_at(edges[e][0],r)
            if image!=target:raise ValueError('symmetry transport')
            raw=words[str(idx)]
            old=tuple(int(x,16) for x in raw) if raw!='-' else ()
            new=tuple(renames[g][m] for m in old)
            recorded=tuple(int(x,16) for x in w) if w!='-' else ()
            if new!=recorded or len(new)>23 or play(target,new) not in frames:
                raise ValueError('solution provenance')
            n+=1
    return dict(rows=n,lean_action_bijection=len(mapped),source_bodies=len(sources),
                sha256_lean_export=hashlib.sha256(lean_export.read_bytes()).hexdigest(),
                scope='Native coordinate linkage to checked Lean orbit theorem; the TSV parser and schedule indexing are not formalized.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('folder','edge_index','lean_export'):p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(main(a.folder,a.edge_index,a.lean_export),indent=2))
