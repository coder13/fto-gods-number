"""Stream disjoint legal body ranges from the exhaustive edge orbit index.

Default execution is a small bounded preflight. A full run requires explicit
edge and centre-pair ranges. The edge index is built with pair_minimum.cpp.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from global_checker_target_ownership import Canonical
from global_checker_target_shards import N, body_at, edge_min, group_check
from model import group_actions, require, solved
from pair_minimum import write_actions

EDGES=416888
PAIRS=N*N
EDGE_SHA256='091deb46347a05e5b571e75d68990bca89c0f7fb9e29fe771f458850d05d6cfa'


def build_edges(path):
    require(not path.exists(),'edge index already exists')
    with TemporaryDirectory() as td:
        exe=Path(td)/'edge-index';actions=Path(td)/'actions'
        subprocess.run(['c++','-O3','-std=c++17',
                        str(Path(__file__).with_name('pair_minimum.cpp')),'-o',str(exe)],check=True)
        with actions.open('w') as f:write_actions(f)
        with actions.open() as src,path.open('x') as dst:
            subprocess.run([str(exe),'--edge-census'],stdin=src,stdout=dst,check=True)
    # Check the finished index before using it.
    load_edges(path)


def load_edges(path):
    require(sha256(path.read_bytes()).hexdigest()==EDGE_SHA256,'edge index digest')
    actions={}
    for p,c in group_actions():
        actions.setdefault(p[24:36],set()).add(c[24:36])
    require(len(actions)==48 and all(len(v)==12 and
            len({c.index(24) for c in v})==12 for v in actions.values()),
            'edge normalization action')
    out=[];mass=0;previous=None
    with path.open() as f:
        for line in f:
            raw,h=line.split();h=int(h)
            require(len(raw)==12 and set(raw)==set('0123456789ab') and h>0 and 576%h==0,
                    'edge index row')
            edge=bytes(24+int(c,16) for c in raw)
            require(previous is None or previous<edge,'edge index order')
            previous=edge;out.append((edge,h));mass+=576//h
    require(len(out)==EDGES and mass==239500800,'edge index mass')
    return out


def targets(can,edge_index,edge_start,edge_stop,pair_start,pair_stop):
    require(0<=edge_start<=edge_stop<=EDGES and 0<=pair_start<=pair_stop<=PAIRS,
            'range')
    for ei in range(edge_start,edge_stop):
        edge,h=edge_index[ei]
        e,stab=edge_min(can,solved[:24]+edge+solved[36:])
        require(e==edge and len(stab)==h,'edge projection linkage')
        for rank in range(pair_start,pair_stop):
            b=body_at(edge,rank)
            # Only edge stabilizers can improve a body whose edge is minimal.
            images=[can.apply(solved[:24]+b,g)[24:] for g in stab]
            if b!=min(images):continue
            s=sum(x==b for x in images)
            require(h%s==0,'body stabilizer')
            yield ei,rank,b,s


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edge_index',type=Path)
    p.add_argument('--build',action='store_true')
    p.add_argument('--edge-start',type=int,default=0)
    p.add_argument('--edge-stop',type=int,default=1)
    p.add_argument('--pair-start',type=int,default=0)
    p.add_argument('--pair-stop',type=int,default=4)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.build:
        build_edges(a.edge_index);return
    start=perf_counter();group_check();can=Canonical();edges=load_edges(a.edge_index)
    require(a.output is not None,'output path required')
    total=0;mass=0;digest=sha256()
    with a.output.open('x') as f:
        for ei,rank,b,h in targets(can,edges,a.edge_start,a.edge_stop,a.pair_start,a.pair_stop):
            row=f'{ei}\t{rank}\t{b.hex()}\t{h}\n'
            f.write(row);digest.update(row.encode());total+=1;mass+=576//h
    print(json.dumps(dict(edge_range=[a.edge_start,a.edge_stop],
                          pair_range=[a.pair_start,a.pair_stop],bodies=total,
                          raw_body_mass=mass,sha256=digest.hexdigest(),
                          seconds=perf_counter()-start),indent=2))


if __name__=='__main__':main()
