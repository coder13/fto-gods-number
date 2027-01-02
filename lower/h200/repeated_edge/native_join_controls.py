"""Compare the native hash join to a shallow exact Python join."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import group_actions, moves, play, solved, step
from native_body_join import join


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    root=solved[24:]
    bodies=[play(solved,(1,4))[24:],play(solved,(3,8))[24:]]
    acts=group_actions()
    comm=[[step(moves[i],moves[j])==step(moves[j],moves[i])
           for j in range(8)] for i in range(8)]
    def paths(w=()):
        yield w
        if len(w)==2:return
        for m in range(16):
            ok=True
            for prev in reversed(w):
                f,g=m%8,prev%8
                if f==g:ok=False;break
                if not comm[f][g]:break
                if g>f:ok=False;break
            if ok:yield from paths(w+(m,))
    words=list(paths())
    def move(b,w):return play(solved[:24]+b,w)[24:]
    def act(b,g):
        p,c=acts[g]
        return bytes(c[b[j-24]] for j in p[24:])
    index=defaultdict(list)
    for u in words:
        b=move(root,u)
        for g in range(len(acts)):index[act(b,g)].append((u,g))
    expected=set()
    for r,b in enumerate(bodies):
        for v in words:
            for u,g in index[move(b,v)]:expected.add((r,u,g,v))
    candidates,stats=join(root,bodies,2,2)
    actual={(r,u,g,v) for r,u,g,v in candidates
            if act(move(root,u),g)==move(bodies[r],v)}
    if actual!=expected:raise ValueError('join mismatch')
    report=dict(forward=2,reverse=2,exact_matches=len(actual),native=stats,
                scope='Full tuple equality against a shallow exact Python join.')
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
