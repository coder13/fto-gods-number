"""Optimistic capacity of <=12 setup turns plus one B/A/B interruption."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import tempfile
from global_checker_fixed13_ceiling import normal_counts
from model import moves, require

def run():
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'count'
        source=Path(__file__).with_suffix('.cpp')
        subprocess.run(['c++','-O3','-std=c++17',str(source),'-o',str(exe)],check=True)
        raw=subprocess.check_output([str(exe)],input=' '.join(str(x) for m in moves for x in m),text=True)
    hist={};inter={}
    for line in raw.splitlines():
        v=line.split()
        if v[0]=='hist':hist[int(v[1])]=int(v[2])
        elif v[0]=='inter':
            move,k,reps=map(int,v[1:4]);caps=list(map(int,v[4:]))
            require(k*reps==933120 and len(caps)==11,'double coset census')
            inter[move]=caps
    require(sum(hist.values())==933120 and len(inter)==8,'group census')
    # For fixed a, two (u,v) pairs yield the same permutation u*a*v
    # exactly when related by K=H intersect aHa^-1. The program counts
    # the minimum d(uk)+d(z phi(k)) over k in K, z=v^-1. Each orbit
    # has a unique representative with u the chosen right-coset leader.
    # Different a and the B-only case can overlap, hence the sum is a cap.
    suffix=[sum(n for d,n in hist.items() if d<=l) for l in range(12)]
    for caps in inter.values():
        for l in range(1,12):suffix[l]+=caps[l-1]
    # Independent direct enumeration of the shortest double-coset layers.
    from global_checker_face_transversal import mul, identity
    from global_checker_route import A,B
    gens=[moves[i] for f in B for i in (f,f+8)]
    depths={identity:0};front=[identity]
    for d in range(1,4):
        nxt=[]
        for x in front:
            for g in gens:
                y=mul(x,g)
                if y not in depths:depths[y]=d;nxt.append(y)
        front=nxt
    for a in A:
        for i in (a,a+8):
            reached=set()
            for u,du in depths.items():
                for v,dv in depths.items():
                    if du+dv<=3:
                        reached.add(mul(mul(u,moves[i]),v))
            require(len(reached)==inter[i][3],'direct length-four double coset')
    prefixes=sum(normal_counts(12))
    positions=31408133379194880000000
    # Overcounts across different interruption moves, prefixes, and suffixes.
    return dict(prefixes=prefixes,subgroup_size=sum(hist.values()),suffix_caps=suffix,
                double_coset_caps=inter,
                positions=positions,one_side_cap=prefixes*suffix[11],
                both_sides_cap=2*prefixes*suffix[11],
                both_sides_fraction=2*prefixes*suffix[11]/positions,
                scope='Upper bound on the specified restricted language, not on all 23-turn scrambles. '
                'Double-coset counts are exact per interruption; sums overcount across interruptions, prefixes and sides.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path);a=p.parse_args()
    r=run();s=json.dumps(r,indent=2)+'\n'
    if a.output:
        with a.output.open('x') as f:f.write(s)
    print(s,end='')
