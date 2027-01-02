"""Independently replay and audit scheduled complete-body certificates."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from global_checker_target_schedule import load_edges
from global_checker_target_shards import body_at
from model import corner_tree, group_actions
from extend23 import check

def main(folder, edge_index):
    edges=load_edges(edge_index)
    corners=sorted(corner_tree())
    actions=[(p,c+bytes(196)) for p,c in group_actions()]
    bodies={};previous=None;count=mass=0
    with gzip.open(folder/'solutions.tsv.gz','rt') as f:
        for line in f:
            e,r,k,w=line.split()
            e,r,k=map(int,(e,r,k))
            coord=(e,r,k)
            if previous is not None and coord<=previous:raise ValueError('schedule order')
            previous=coord
            if not (0<=e<len(edges) and 0<=r<369600**2 and 0<=k<11520):
                raise ValueError('coordinate bounds')
            if (e,r) not in bodies:
                b=body_at(edges[e][0],r)
                images=[bytes(b[j-24] for j in p[24:]).translate(c) for p,c in actions]
                if min(images)!=b:raise ValueError('noncanonical body')
                bodies[e,r]=(b,[g for g,v in enumerate(images) if v==b])
            b,stab=bodies[e,r]
            corner=corners[k]
            images=[bytes(corner[j] for j in actions[g][0][:24]).translate(actions[g][1])
                    for g in stab]
            if min(images)!=corner:raise ValueError('noncanonical corner')
            h=images.count(corner)
            if not h or 576%h:raise ValueError('stabilizer')
            word=tuple(int(c,16) for c in w) if w!='-' else ()
            check(corner+b,word)
            mass+=576//h;count+=1
    report=json.loads((folder/'report.json').read_text())
    if count!=report['distinct_keys'] or mass!=report['raw_framed_mass']:
        raise ValueError('count mismatch')
    if len(bodies)!=len(report['reports']):
        raise ValueError('body count')
    return dict(keys=count,body_orbits=len(bodies),raw_framed_mass=mass,
                rotation_classes=mass//12,
                compressed_sha256=hashlib.sha256((folder/'solutions.tsv.gz').read_bytes()).hexdigest(),
                scope='Replay and canonical schedule audit; historical overlap limited to report prior.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('edge_index',type=Path)
    a=p.parse_args();print(json.dumps(main(a.folder,a.edge_index),indent=2))
