"""Test additive face-class cost partitioning on a two-edge/centre pattern.

Each move costs one in exactly one of the two tables. The sum of their
distances is an admissible lower bound. Taking a maximum over symmetries
is also admissible. This experiment measures pruning, not search speed.
"""
import argparse
from collections import Counter
import hashlib
import mmap
from pathlib import Path
import random
import subprocess
import tempfile

from edge_center_pattern import build, project
from model import frames, group_actions, moves, play, solved, step

HERE=Path(__file__).resolve().parent
CLASSES=({0,1,2,5},{3,4,6,7})


def check_classes():
    edges=[{i for i in range(24,36) if moves[m][i]!=i} for m in range(8)]
    for a in range(8):
        for b in range(a):
            if edges[a]&edges[b] and (a in CLASSES[0]) == (b in CLASSES[0]):
                raise ValueError('face adjacency mismatch')
        if sum(bool(edges[a]&edges[b]) for b in range(8) if a!=b)!=3:
            raise ValueError('face degree mismatch')


def run(samples,seed):
    check_classes()
    rng=random.Random(seed)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for name in ('class_cost_pattern','edge_center_pattern'):
            subprocess.run(['c++','-O3','-std=c++17',str(HERE/(name+'.cpp')),
                            '-o',str(root/name)],check=True)
            build(root/name,root/name)
        files=[(root/p).open('rb') for p in ('class_cost_pattern.A',
               'class_cost_pattern.B','edge_center_pattern')]
        maps=[mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) for f in files]
        try:
            a,b,ordinary=maps
            def h(s):
                k=project(s)
                return a[k]+b[k],ordinary[k]
            if any(h(f)!=(0,0) for f in frames):
                raise ValueError('goal distance')
            for _ in range(100):
                s=play(solved,[rng.randrange(16) for _ in range(25)])
                for m in moves:
                    x,y=h(s),h(step(s,m))
                    if any(abs(u-v)>1 for u,v in zip(x,y)):
                        raise ValueError('consistency')
            actions=group_actions()[::36]
            for depth in (8,12,16,20,23):
                pruned=Counter()
                maxima=[0,0,0]
                for _ in range(samples):
                    s=solved
                    for j in range(depth):
                        s=step(s,rng.choice(moves))
                    hs=[h(step(c,step(s,p))) for p,c in actions]
                    vals=(max(x for x,y in hs),max(y for x,y in hs),
                          max(max(x,y) for x,y in hs))
                    for j,v in enumerate(vals):
                        maxima[j]=max(maxima[j],v)
                        pruned[j]+=v>23-depth
                print('depth',depth,'pruned additive/ordinary/max',
                      [pruned[j] for j in range(3)],'maxima',maxima,flush=True)
        finally:
            for m in maps: m.close()
            for f in files: f.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--samples',type=int,default=128)
    p.add_argument('--seed',type=int,default=41)
    a=p.parse_args()
    if not 1<=a.samples<=10000: p.error('invalid sample count')
    run(a.samples,a.seed)


if __name__=='__main__':
    main()
