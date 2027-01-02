"""Exact lower bounds from 4-edge/one-color quotients, on control A neighbors."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import moves, frames, play
from guard_cover_routes import tables
from guard_cover_smt import S


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--binary',required=True)
    args=ap.parse_args()
    start=time.monotonic()
    _,ix,selected,_=tables(json.loads((HERE/'guard-cover-local12.json').read_text()))
    def hit(x):
        return any(ix[s][tuple(sorted(tuple(sorted(i for i in S[s] if x[i]==c))
                    for c in {x[i] for i in S[s]}))] in selected[s] for s in range(2))
    a=bytes.fromhex((HERE.parent/'results/single-target/A.tsv').read_text().split()[1])
    neighbors={}
    for m in range(16):
        for n in range(16):
            y=play(a,[m,n])
            if hit(y): neighbors.setdefault(y,[m,n])
    assert len(neighbors)==96
    states=[a]+list(neighbors)
    # Three fixed edge sets, with one colour on either side.
    patterns=[(e,c) for e in [(0,1,2,3),(0,2,4,6),(1,3,5,11)]
                     for c in (36,40)]
    out=[]
    for edges,color in patterns:
        def inverse_sites(p,lo,n):
            return [p[lo:lo+n].index(lo+i) for i in range(n)]
        lines=[]
        for p in moves:
            lines.append(' '.join(map(str,inverse_sites(p,24,12)+inverse_sites(p,36,24))))
        def project(x):
            e=[x[24:36].index(24+i) for i in edges]
            c=[i for i,v in enumerate(x[36:60]) if v==color]
            assert len(c)==3
            return ' '.join(map(str,e+c))
        # Independently enumerate the radius-two projected neighborhood
        # using native full-state moves. The projection is deterministic.
        near = {}
        for depth in range(3):
            words = [()] if depth == 0 else [(m,) for m in range(16)] if depth == 1 else [
                (m,n) for m in range(16) for n in range(16)]
            for f in frames:
                for word in words:
                    near.setdefault(project(play(f,word)),depth)
        lines.append(str(len(frames)))
        lines.extend(project(f) for f in frames)
        lines.append(str(len(states)+len(near)))
        lines.extend(project(x) for x in states)
        lines.extend(near)
        t=time.monotonic()
        r=subprocess.run([args.binary],input='\n'.join(lines)+'\n',text=True,
                         capture_output=True,check=True)
        vals=r.stdout.splitlines()
        reached,diameter=map(int,vals[0].split())
        distances=list(map(int,vals[1:]))
        assert len(distances)==len(states)+len(near) and 0<reached<=11880*2024
        assert all(0<=d<=diameter for d in distances)
        assert distances[len(states):] == list(near.values())
        distances=distances[:len(states)]
        out.append(dict(edges=edges,color=color,reached=reached,max_goal_distance=diameter,
                        radius_two_controls=len(near),
                        control=distances[0],neighbors=distances[1:],
                        seconds=round(time.monotonic()-t,3)))
    bounds=[max(p['neighbors'][i] for p in out) for i in range(len(neighbors))]
    print(json.dumps(dict(prefixes=list(neighbors.values()),patterns=out,
                          max_lower_bound=max(bounds),excluded_at_21=sum(d>21 for d in bounds),
                          seconds=round(time.monotonic()-start,3),
                          scope='Exact projected distances to any of 12 goals. '
                          'Distances <=21 do not establish full-state solutions.'),indent=2))

if __name__=='__main__':main()
