"""Identical sibling batches for the strict one-side and pair probes."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import sys

from scan import A, B, ORDER, ROOT
from model import allow, group_actions, moves, play, step, frames, solved, require
from quotient import actions
from structure import NAMES
import convert

RESULTS = ROOT/'lower/h200/results'
SPLICE = RESULTS/'global-splice-answers.tsv'
HITS = RESULTS/'global-template-hits.tsv'
ALL = (1<<16)-1


def decode(word):
    return [int(x,16) for x in word]


def cases():
    # One count per distinct parent body per remaining budget. Keep all
    # known continuation moves at duplicate parents as positive controls.
    roots = set()
    n = 0
    adjacent = defaultdict(int)
    for line in SPLICE.read_text().splitlines():
        state, word = line.split()
        x = bytes.fromhex(state)
        w = decode(word)
        require(15 <= len(w) <= 23 and play(x,w) in frames,'splice replay')
        n += 1
        roots.add(x[24:])
        for d in range(7,14):
            parent = play(x,w[:-d-1])[24:]
            adjacent[d,parent] |= 1 << w[-d-1]
    require(n == 4283 and len(roots) == 375,'splice inputs')
    for (d,parent), known in sorted(adjacent.items()):
        yield ('near',d,parent,ALL,known)
    # A second 12-turn cohort, away from the known paths. Eight normal
    # ten-move prefixes per body. Keep all allowed eleventh moves.
    rng = Random(3122407)
    for b in sorted(roots):
        for _ in range(8):
            p = [rng.randrange(16)]
            for _ in range(9):
                p.append(rng.choice([m for m in range(16) if allow[p[-1]*16+m]]))
            children = sum(1 << m for m in range(16) if allow[p[-1]*16+m])
            yield ('normal',12,play(solved[:24]+b,p)[24:],children,0)
    # These are the exact hits recorded by the separate unnamed template
    # study. Only the recorded branch, with its original names, is scored.
    seen = Counter()
    for line in HITS.read_text().splitlines():
        b,p,y,d,t = line.split()
        p = decode(p)
        d = int(d)
        x = solved[:24] + bytes.fromhex(b)
        require(x[24:] in roots and len(p)==23-d and int(t)<=d and
                play(x,p)[24:]==bytes.fromhex(y),'template replay')
        seen[d] += 1
        yield ('template',d,play(x,p[:-1])[24:],1 << p[-1],0)
    require(seen=={7:2,8:17,9:136},'archived hits')


def maps():
    # Send each marked pair to native U, BL. For each move m determine
    # n satisfying (x m) p = (x p) n, including the reflected frames.
    by_pair = {}
    for p,c in group_actions():
        if step(c,step(solved,p)) != solved:
            continue
        pair = tuple(i for i in range(8) if c[36+i] in (38,41))
        if pair in by_pair:
            continue
        require({step(c,step(x,p)) for x in frames}==set(frames),'goal transport')
        rename = bytes([step(p,n) for n in moves].index(step(m,p)) for m in moves)
        require(sorted(rename)==list(range(16)),'move transport')
        by_pair[pair] = (p,c,rename)
    require(len(by_pair)==12,'pair count')
    return [by_pair[pair] for side in (A,B) for pair in combinations(side,2)]


def mark(x,p,c):
    # Locate the six edge pieces in cyclic order and the three sites
    # carrying each of the two repeated centre colours.
    e = bytes(c[x[p[i]]] for i in ORDER[:12])
    z = bytes(c[x[p[i]]] for i in ORDER[12:24])
    xs = bytes(e.index(i) for i in ORDER[6:12])
    ys = bytes(i for col in (38,41) for i,v in enumerate(z) if v==col)
    require(len(ys)==6,'centre triples')
    return xs+ys


def physical(body):
    # Both projections discard corners. Choose solved corners so every
    # physical parent is already in the solver's fixed-corner frame.
    x = solved[:24]+body
    y = bytearray(i//9 for i in range(72))
    a = {0,3,5,6}
    for pos, ((i,j),faces) in enumerate(zip(convert.edges,convert.facepairs,strict=True),24):
        labels = convert.facepairs[x[pos]-24]
        for f in faces:
            label, = [k for k in labels if (k in a)==(f in a)]
            y[9*f+3+3-i//2-j//2] = label
    for pos in range(36,60):
        y[9*convert.native.index(solved[pos]-36)+6+pos%3] = convert.native.index(x[pos]-36)
    require(convert.project(y)==x,'inverse sticker map')
    return y


def write(folder):
    ren = maps()
    with (folder/'pair.in').open('wb') as q, (folder/'ae.in').open('wb') as ae, \
         (folder/'cases.tsv').open('w') as cases_out:
        q.write(actions()+b''.join(w for p,c,w in ren))
        ae.write((' '.join(NAMES[i] for i in range(16))+'\n').encode())
        for tag,d,b,mask,known in cases():
            x = solved[:24]+b
            q.write(b''.join(mark(x,p,c) for p,c,w in ren))
            ae.write(physical(b))
            print(tag,d,b.hex(),mask,known,sep='\t',file=cases_out)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


if __name__=='__main__':
    write(Path(sys.argv[1]))
