"""Experimental admissible two-edge/centre-orbit pattern database.

The table uses all 12 goal frames. Taking the maximum over any fixed set
of the native move-preserving symmetries remains admissible. This probe
measures pruning on sampled prefixes, not end-to-end speed.
"""
import argparse
from collections import Counter
import hashlib
import mmap
from pathlib import Path
import random
import subprocess
import tempfile

from coverage_probe import selected_bodies
from model import frames, group_actions, identity, moves, play, solved, step
from symmetric import orbit

HERE=Path(__file__).resolve().parent
SITES=orbit(36)
COLORS=sorted(set(solved[i] for i in SITES))
NC=369600


def center_rank(values):
    counts=[3]*4
    total=NC
    rank=0
    for remaining,c in zip(range(12,0,-1),values):
        rank+=sum(total*counts[j]//remaining for j in range(c))
        total=total*counts[c]//remaining
        counts[c]-=1
    if any(counts): raise ValueError('invalid center pattern')
    return rank


def project(s):
    a=s.index(24,24,36)-24
    b=s.index(25,24,36)-24
    e=a*11+b-(b>a)
    c=center_rank(tuple(COLORS.index(s[i]) for i in SITES))
    return e*NC+c


def build(binary,table):
    rows=[]
    for m in moves:
        rows.append([m[24+i]-24 for i in range(12)])
    for m in moves:
        rows.append([SITES.index(m[i]) for i in SITES])
    rows.append([len(frames)])
    for f in frames:
        rows.append([f.index(24,24,36)-24,f.index(25,24,36)-24,
                     *(COLORS.index(f[i]) for i in SITES)])
    data='\n'.join(' '.join(map(str,r)) for r in rows)+'\n'
    subprocess.run([str(binary),str(table)],input=data,text=True,check=True)


def run(samples,seed):
    rng=random.Random(seed)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        binary=root/'build'
        table=root/'dist'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'edge_center_pattern.cpp'),
                        '-o',str(binary)],check=True)
        build(binary,table)
        print('table sha256',hashlib.sha256(table.read_bytes()).hexdigest(),flush=True)
        with table.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as t:
            def h(s): return t[project(s)]
            if any(h(f)!=0 for f in frames): raise ValueError('goal not zero')
            for _ in range(1000):
                w=[rng.randrange(16) for _ in range(rng.randrange(31))]
                s=play(solved,w)
                for m in range(16):
                    if h(s)>1+h(step(s,moves[m])):
                        raise ValueError('inconsistent table')
            _,bodies=selected_bodies()
            bodies=sorted(bodies)
            actions=group_actions()
            # A fixed subset, selected without looking at the sample scores.
            subset=tuple(range(0,len(actions),36))
            stats={}
            for depth in (8,10,11,12,16,20):
                hist=[Counter(),Counter(),Counter()]
                pruned=[0,0,0]
                for _ in range(samples):
                    s=solved[:24]+rng.choice(bodies)
                    last=None
                    for j in range(depth):
                        options=[m for m in range(16)
                                 if last is None or m%8!=last%8]
                        m=rng.choice(options)
                        s=step(s,moves[m]);last=m
                    scores=[]
                    for p,c in actions:
                        # Only edge and center sites are used by project.
                        y=bytes(c[s[p[i]]] for i in range(60))
                        scores.append(h(y))
                    vals=(scores[0],max(scores[i] for i in subset),max(scores))
                    for j,v in enumerate(vals):
                        hist[j][v]+=1
                        pruned[j]+=v>23-depth
                stats[depth]={'pruned_at_budget':pruned,
                              'max_h':[max(x) for x in hist],
                              'histograms':[dict(sorted(x.items())) for x in hist]}
            return stats


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--samples',type=int,default=128)
    p.add_argument('--seed',type=int,default=41)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if not 1<=a.samples<=10000: p.error('invalid sample count')
    import json
    stats=run(a.samples,a.seed)
    result={'samples_per_depth':a.samples,'seed':a.seed,
            'columns':['identity','16 fixed transforms','576 transforms'],
            'depths':stats}
    if a.output:
        with a.output.open('x') as f: json.dump(result,f,indent=2);f.write('\n')
    for d,v in stats.items():
        print('depth',d,'pruned',v['pruned_at_budget'],'max h',v['max_h'])


if __name__=='__main__':
    main()
