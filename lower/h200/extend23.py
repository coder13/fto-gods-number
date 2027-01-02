"""Grow both ends of verified 23-turn paths. Never infer distance from a miss."""
import argparse
from collections import Counter
from dataclasses import dataclass
from functools import cache
import gzip
import json
from operator import itemgetter
from pathlib import Path

from audit_rows import native_end, physical_maps, physical_play
from inverse_six_test import conjugate
from model import (frames, group_actions, identity, play, require, rotations,
                   solved, step, undo)
from neighbor_seeds import simplify_neighbor
from positive import convert, stickers32
from run import fmt, parse

HERE = Path(__file__).resolve().parent
FIXTURE = HERE/'results/extend23'
ACTIONS = [(p, c, itemgetter(*p), c + bytes(196)) for p,c in group_actions()]
GEO = physical_maps()
ALIGNED = {f[:24] for f in frames}
GOALS = {convert.project(y):y for r in stickers32.frames()
         if (y:=step(stickers32.SOLVED,r))}
require(set(GOALS)==set(frames), 'rotation mismatch')


@cache
def inverse(p):
    return bytes(p.index(i) for i in identity)


def representative(x):
    # Restrict the minimum to images with edge 24 in its home slot.
    return min((bytes(get(x)).translate(tr),p) for p,c,get,tr in ACTIONS
               if c[x[p[24]]]==24)


def rename(p, w):
    turn = conjugate(p)
    return [turn[m] for m in w]


def check(x, w, limit=23):
    require(len(x)==60 and len(w)<=limit and all(0<=m<16 for m in w),'invalid word')
    goal = native_end(x,w)
    require(goal in GOALS, 'native replay')
    stickers = physical_play(GOALS[goal],undo(w),GEO)
    require(convert.project(stickers)==x and physical_play(stickers,w,GEO)==GOALS[goal],
            'physical replay')
    return goal


def from_solution(x, w):
    goal = check(x,w)
    p = inverse(rotations[frames.index(goal)])
    u = rename(p,undo(w))
    require(play(solved,u)==step(x,p), 'wrong parent frame')
    return u


def read_parents(path):
    for line in path.read_text().splitlines():
        label,raw = line.split('\t')
        yield label,parse(raw)


def read_ledger(path):
    from audit_rows import corners
    with gzip.open(path,'rt') as f:
        tag,body = f.readline().split()
        require(tag=='FTO1','unknown ledger')
        for i,(corner,line) in enumerate(zip(sorted(corners()),f,strict=True)):
            yield str(i),from_solution(corner+bytes.fromhex(body),parse(line.strip()))


def order_six():
    from order_six import targets
    from order_six_followup import combined
    q = targets()
    for i,w in sorted(combined(q).items()):
        yield str(i),from_solution(q[i],w)


def read_bank(path):
    for line in path.read_text().splitlines():
        x,w = line.split('\t')
        yield bytes.fromhex(x),parse(w)


def cpu_replies(path):
    names = stickers32.moves()
    for line in path.read_text().splitlines():
        if line=='ready':
            continue
        raw,text = line.split('\t')
        require(len(raw)==72 and set(raw)<=set('01234567'),'invalid CPU state')
        if not text:
            continue
        require(all(t in names for t in text.split()),'unknown face')
        w = [convert.move(t) for t in text.split()]
        s = bytes(map(int,raw))
        require(physical_play(s,w,GEO) in GOALS.values(),'invalid CPU word')
        yield convert.project(s),w


@dataclass
class Case:
    label: str
    side: str
    m: int
    u: list
    x: bytes
    key: bytes
    p: bytes

    def fields(self):
        return self.label,self.side,fmt([self.m]),fmt(self.u),self.x.hex()


def search(parents, supplied=()):
    # Store words on common orientations, then check each lifted answer
    # against the actual extension. No inference from a family ID alone.
    known = {}
    def add(x,w):
        check(x,w)
        k,p = representative(x)
        if k not in known or (len(known[k])>22 and len(w)<=22):
            v = rename(p,w)
            check(k,v)
            known[k]=v

    for x,w in supplied:
        add(x,w)
    inputs = {}
    for label,u in parents:
        require(label and label not in inputs,'duplicate or empty parent label')
        x = play(solved,u)
        add(x,undo(u))
        inputs[label]=u
    cases = []
    skipped = 0
    for label,u in inputs.items():
        if len(u)!=23:
            continue
        x = play(solved,u)
        k,p = representative(x)
        shorter = rename(inverse(p),known[k]) if len(known[k])<=22 else None
        if shorter is not None:
            skipped+=1
        for side in ('end','start'):
            for m in range(16):
                if side=='end':
                    v = u+[m]
                    short = simplify_neighbor(m, shorter if shorter is not None else undo(u), True)
                else:
                    # The other endpoint is a different scramble. Reducing
                    # its prefix is safe. Substituting a different path to x
                    # can change the permutation of like-coloured centres.
                    v = [m]+u
                    a = simplify_neighbor(m^8,u,True)
                    short = None if a is None else undo(a)
                y = play(solved,v)
                require(check(y,undo(v),24)==solved,'wrong extension')
                key,r = representative(y)
                cases.append(Case(label,side,m,v,y,key,r))
                if short is not None:
                    add(y,short)
    # One verified <=22 direct neighbour supplies its same-face sibling.
    # This also works when the witness was transported from another parent.
    by_turn = {(c.label,c.m):c for c in cases if c.side=='end'}
    for c in by_turn.values():
        if c.key in known and len(known[c.key])<=22:
            sibling = by_turn[c.label,c.m^8]
            if sibling.key not in known:
                add(sibling.x,[c.m^8]+rename(inverse(c.p),known[c.key]))
    closed, pending = [], {}
    for c in cases:
        if c.key in known:
            w = rename(inverse(c.p),known[c.key])
            check(c.x,w)
            closed.append((c,w))
        else:
            pending.setdefault(c.key,c)
    stats = dict(inputs=len(inputs), paths23=sum(len(w)==23 for w in inputs.values()),
                 parents_with_shortcut=skipped, extensions=len(cases),
                 orbits=len({c.key for c in cases}), closed=len(closed),
                 closed_by_side=dict(Counter(c.side for c,w in closed)),
                 pending_by_side={s:len({c.key for c in cases if c.side==s and
                                   c.key not in known}) for s in ('end','start')},
                 pending_orbits=len(pending),
                 pending_aligned=sum(c.x[:24] in ALIGNED for c in pending.values()))
    return stats,closed,list(pending.values())


def raw_input(c):
    x = physical_play(stickers32.SOLVED,c.u,GEO)
    require(convert.project(x)==c.x,'wrong input')
    y, = [s for p in stickers32.frames() if convert.project(s:=step(x,p))[:4]==solved[:4]]
    return ''.join(map(str,y))


def write_output(out,result):
    stats,closed,pending = result
    out.mkdir(parents=True,exist_ok=False)
    with (out/'closed.tsv').open('w') as f:
        for c,w in closed:
            print(*c.fields(),fmt(w),sep='\t',file=f)
    with (out/'pending.tsv').open('w') as f, (out/'solver.in').open('w') as g:
        for c in pending:
            print(*c.fields(),fmt(undo(c.u)),sep='\t',file=f)
            print(raw_input(c),file=g)
    # Optional priority subset. Keep the complete queue unchanged.
    with (out/'aligned.tsv').open('w') as f, (out/'aligned.in').open('w') as g:
        for c in pending:
            if c.x[:24] in ALIGNED:
                print(*c.fields(),fmt(undo(c.u)),sep='\t',file=f)
                print(raw_input(c),file=g)
    (out/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument('--parents',type=Path,default=FIXTURE/'parents.tsv')
    source.add_argument('--ledger',type=Path)
    source.add_argument('--six',action='store_true')
    parser.add_argument('--bank',type=Path,action='append',default=[])
    parser.add_argument('--cpu',type=Path,action='append',default=[])
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    parents=(order_six() if args.six else read_ledger(args.ledger) if args.ledger else
             read_parents(args.parents))
    bank=[v for path in args.bank for v in read_bank(path)]
    bank.extend(v for path in args.cpu for v in cpu_replies(path))
    result=search(parents,bank)
    write_output(args.out,result)
    print(json.dumps(result[0],indent=2))
