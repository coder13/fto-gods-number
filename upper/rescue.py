"""Orbit reduction of explicit positions surviving the 10+22 test.
Run in data/upper with the path to a file produced by anchors --transfer
--left. Require the entire generated orbit in the input before removing it.
"""
from pathlib import Path
import sys
from extended_check import transformations
from convert import project, initial


def representatives(path):
    group=transformations()
    pending={}
    for raw in path.read_text().splitlines():
        state=project(list(map(int,raw)))
        assert state[:4]==initial[:4] and state not in pending
        pending[state]=raw
    total=len(pending)
    n=0
    for x in sorted(pending):
        if x not in pending:
            continue
        head,tail=x[:24],x[24:]
        orbit=set()
        for left,right,col in group:
            corner=bytes(left(head)).translate(col)
            if corner[:4]==initial[:4]:
                orbit.add(corner+bytes(right(tail)).translate(col))
        assert x in orbit and len(orbit)<=48
        print(min(pending.pop(y) for y in orbit),len(orbit))
        n+=1
    assert not pending
    print('representatives',n,'positions',total,file=sys.stderr)


if __name__=='__main__':
    representatives(Path(sys.argv[1]))
