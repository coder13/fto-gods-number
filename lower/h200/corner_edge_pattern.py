"""Probe an exact three-edge/full-corner pattern database.

All 12 goal frames are sources. The projection drops centres and the other
edges, so its distance is a lower bound on the full state's distance.
"""
import argparse
from itertools import permutations
import mmap
from operator import itemgetter
from pathlib import Path
import random
import subprocess
import tempfile

from edge_center_pattern import build as build_edge_center, project as edge_center
from model import corner_tree, frames, group_actions, moves, solved, step

HERE=Path(__file__).resolve().parent
EDGES={p:i for i,p in enumerate(permutations(range(12),3))}
CORNERS=sorted(corner_tree())
CORNER_INDEX={c:i for i,c in enumerate(CORNERS)}


def project(s):
    e=tuple(s.index(i,24,36)-24 for i in (24,25,26))
    return CORNER_INDEX[s[:24]]*1320+EDGES[e]


def build(binary,table):
    rows=[[m[24+i]-24 for i in range(12)] for m in moves]
    rows.append([len(CORNERS)])
    gets=[itemgetter(*m[:24]) for m in moves]
    for c in CORNERS:
        rows.append([CORNER_INDEX[bytes(get(c))] for get in gets])
    rows.append([len(frames)])
    for f in frames:
        rows.append([CORNER_INDEX[f[:24]],*(f.index(i,24,36)-24 for i in (24,25,26))])
    data='\n'.join(' '.join(map(str,r)) for r in rows)+'\n'
    subprocess.run([str(binary),str(table)],input=data,text=True,check=True)


def run(samples,seed):
    rng=random.Random(seed)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for name,builder in (('corner_edge_pattern',build),('edge_center_pattern',build_edge_center)):
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/(name+'.cpp')),
                            '-o',str(root/name)],check=True)
            builder(root/name,root/(name+'.bin'))
        with (root/'corner_edge_pattern.bin').open('rb') as f, \
             (root/'edge_center_pattern.bin').open('rb') as g, \
             mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as ce, \
             mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as ec:
            def h(s): return ce[project(s)],ec[edge_center(s)]
            if any(h(f)!=(0,0) for f in frames):
                raise ValueError('goal distance')
            for _ in range(1000):
                s=solved
                for _ in range(rng.randrange(31)): s=step(s,rng.choice(moves))
                x=h(s)
                for m in moves:
                    y=h(step(s,m))
                    if any(abs(a-b)>1 for a,b in zip(x,y)):
                        raise ValueError('inconsistent projection')
            actions=group_actions()[::36]
            for depth in (10,12,14,16,18,20):
                pruned=[0]*3; maxima=[0]*3
                for _ in range(samples):
                    s=solved
                    for _ in range(depth): s=step(s,rng.choice(moves))
                    values=[h(step(c,step(s,p))) for p,c in actions]
                    scores=(max(x for x,y in values),max(y for x,y in values),
                            max(max(x,y) for x,y in values))
                    for i,v in enumerate(scores):
                        maxima[i]=max(maxima[i],v)
                        pruned[i]+=v>23-depth
                print('depth',depth,'pruned corner-edge/edge-centre/max',pruned,
                      'maxima',maxima,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--samples',type=int,default=128)
    p.add_argument('--seed',type=int,default=41)
    a=p.parse_args()
    if not 1<=a.samples<=10000: p.error('invalid sample count')
    run(a.samples,a.seed)


if __name__=='__main__':
    main()
