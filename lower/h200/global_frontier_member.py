"""A reproducible membership test for the counted subset of 23-turn solutions.

Read native full-state hex, one legal state per line. A question mark means
outside this subset. It is never evidence of distance greater than 23.
"""
import argparse
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess
import sys

from extend23 import check, inverse, rename
from global_frontier_lift import anchor, R
from model import frames, group_actions, moves, play, require, rotations, solved, step, undo
from run import fmt, parse


def shape(x):
    names = {}
    return x[24:36]+bytes(names.setdefault(a,len(names)) for a in x[36:])


def orient(x):
    return min(rotations, key=lambda p:step(x,p)[24:36])


@cache
def align(edge, last):
    goal, = [f for f in frames if f[24:36]==edge]
    options = [(p,c) for p,c in group_actions() if step(c,step(goal,p))==solved
               and (last is None or rename(p,[last])==[8])]
    require(len(options)==(48 if last is None else 3),'frame/turn stabilizer')
    return min(options)


def routes(folder, states):
    data = b''.join(step(x,orient(x))[24:] for x in states)
    raw = subprocess.check_output([folder/'frontier_route'],cwd=folder,input=data)
    paths = raw.decode().splitlines()
    require(len(paths)==len(states),'route count')
    return [None if p=='?' else [] if p=='-' else parse(p) for p in paths]


class Route:
    def __init__(self,x,w):
        self.rot = orient(x)
        self.base = shape(step(x,self.rot))
        goal = play(step(x,self.rot),w)
        self.p,self.c = align(goal[24:36], w[-1] if w else None)
        require(shape(step(self.c,step(goal,self.p)))==shape(solved),'projection mismatch')
        self.adj = int(bool(w))
        self.setup = w[:-1]

    def to_anchor(self,x):
        z = step(x,self.rot)
        require(shape(z)==self.base,'wrong template')
        return step(self.c, step(play(z,self.setup),self.p))

    def from_anchor(self,y):
        z = step(inverse(self.c),step(y,inverse(self.p)))
        return step(play(z,undo(self.setup)),inverse(self.rot))

    def solution(self,bank,x):
        w = bank[self.adj].get(self.to_anchor(x))
        if w is None or len(self.setup)+len(w)>23:
            return None
        path = rename(inverse(self.rot), self.setup+rename(inverse(self.p),w))
        check(x,path)
        return path


def audit(folder,bank):
    # All 12 x 16 endpoint/turn choices have exactly three normalizers.
    for f in frames:
        for m in [None,*range(16)]:
            align(f[24:36],m)
    rng = random.Random(11452)
    states = []
    for d in range(12):
        for i in range(12):
            w = []
            while len(w)<d:
                m = rng.randrange(16)
                if not w or m%8!=w[-1]%8:
                    w.append(m)
            states.append(play(frames[i],w))
    paths = routes(folder,states)
    depths = Counter()
    rows = 0
    full_sweep = False
    digest = sha256()
    transformed = []
    for i,(x,w) in enumerate(zip(states,paths,strict=True)):
        require(w is not None and len(w)<=i//12,'lost shallow scramble')
        depths[len(w)] += 1
        route = Route(x,w)
        eligible = [y for y,v in bank[route.adj].items() if len(route.setup)+len(v)<=23]
        if len(w)==11 and not full_sweep:
            require(len(eligible)==5045,'last shell')
            full_sweep = True
            sample = eligible
        else:
            sample = rng.sample(eligible,8)
        seen = set()
        for y in sample:
            t = route.from_anchor(y)
            require(orient(t)==route.rot and route.to_anchor(t)==y,'transport')
            s = route.solution(bank,t)
            require(s is not None and t not in seen,'lost/duplicate completion')
            seen.add(t)
            digest.update(t+bytes([len(s)])+bytes(s))
            rows += 1
        for r in rotations:
            z = step(t,r)
            transformed.append(z)
            require(Route(z,w).solution(bank,z) is not None,'rotation')
        outsider = next((y for y,v in bank[route.adj].items() if len(route.setup)+len(v)>23),None)
        if outsider is not None:
            require(route.solution(bank,route.from_anchor(outsider)) is None,'cost overrun')
    require(set(depths)==set(range(12)) and full_sweep,'depth samples')
    require(routes(folder,transformed)==[w for w in paths for _ in rotations],'rotation route')
    return dict(depths=dict(sorted(depths.items())),transported=rows,rotated=len(transformed),
                sha256=digest.hexdigest())


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--audit',action='store_true')
    opt = p.parse_args()
    folder = opt.folder.resolve()
    data = gzip.decompress((R/'global-frontier-returns.tsv.gz').read_bytes())
    bank = anchor(data+(R/'global-return-seeds.tsv').read_bytes())
    if opt.audit:
        print(json.dumps(audit(folder,bank),indent=2))
    else:
        inputs = [bytes.fromhex(s.strip()) for s in sys.stdin]
        require(all(len(x)==60 for x in inputs),'state width')
        for x,w in zip(inputs,routes(folder,inputs),strict=True):
            s = None if w is None else Route(x,w).solution(bank,x)
            print('?' if s is None else fmt(s) or '-')
