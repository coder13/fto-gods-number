"""Audit the B-corner criterion on aligned mixed-entry receipts.

This checks the B routes and their corner projections. Entry replay and
the provenance of the receipt are checked by the separate mixed audit.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from model import identity, play, require

P = bytes.fromhex(
    '050407060100030209080b0a0d0c0f0e11101312151417161c1d1e1f18191a1b'
    '202122232d2e2f303132393a3b2425262728293637383334352a2b2c')
TIPS = tuple((0x3b3a393837363231302f2e2d).to_bytes(12,'little'))
BTIPS = tuple(P[j] for j in TIPS)
INDEX = {v:i for i,v in enumerate(BTIPS)}
FLIP = tuple((0x840b132a6579 >> (4*i)) % 16 for i in range(12))
A = (0,1,2,5,8,9,10,13)
B = (3,4,7,6,11,12,15,14)
B_TO_A = dict(zip(B,A))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(receipts, paths):
    from itertools import zip_longest
    counts=Counter()
    lengths=Counter()
    classes=Counter()
    require(all(P[P[i]]==i for i in range(60)), 'involution')
    with receipts.open() as a, paths.open() as b:
        for x,y in zip_longest(a,b):
            require(x is not None and y is not None, 'row count')
            t,v,u,w,h=x.split()
            t2,v2,u2,w2,route=y.split()
            require((t,v,u,w)==(t2,v2,u2,w2), 'route row')
            require(max(int(t)>>60,int(u)>>60)<=13, 'entry budget')
            h=bytes.fromhex(h)
            require(len(h)==60 and sorted(h)==list(range(60)), 'permutation')
            bword=[int(c,16) for c in route]
            require(all(m in B_TO_A for m in bword), 'B generator')
            require(play(identity,bword)==h, 'physical alignment route')
            aword=[B_TO_A[m] for m in bword]
            a=play(identity,aword)
            c=tuple(INDEX[h[j]] for j in BTIPS)
            require(sorted(c)==list(range(12)), 'tip permutation')
            require(all(P[a[TIPS[i]]]==h[BTIPS[i]] for i in range(12)),
                    'conjugated corner action')
            require(c not in (tuple(range(12)),FLIP), 'exceptional offset')
            counts['nonexceptional']+=1
            lengths[len(bword)]+=1
            classes[c]+=1
    return dict(rows=counts['nonexceptional'],distinct_corner_actions=len(classes),
                route_lengths=dict(sorted(lengths.items())),
                corner_class_multiplicities=sorted(classes.values()),
                receipts_sha256=sha(receipts),paths_sha256=sha(paths))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('receipts',type=Path)
    ap.add_argument('paths',type=Path)
    ap.add_argument('--check',type=Path)
    a=ap.parse_args()
    result=json.dumps(audit(a.receipts,a.paths),indent=2,sort_keys=True)+'\n'
    if a.check:
        require(a.check.read_text()==result,'report mismatch')
    else:
        print(result,end='')


if __name__=='__main__':
    main()
