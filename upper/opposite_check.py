"""Independently replay opposite-side entrance words in the native model.

Run in data/upper after route_inputs.py and opposite. Neither solver ranks
nor the numeric T configuration ID is used for accepting an entrance.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from convert import apply, faces, move, project, rows
from join_data import A, action
from route_queue import MAP


def check(source, prefix):
    table = Path('route-map.bin').read_bytes()
    assert sha256(table).hexdigest() == MAP and table[:4] == b'FTR1'
    offset = 28 + 1396*12 + 16*48
    assert len(table) == offset + 25*447120
    targets = {table[i:i+24]:table[i+24] for i in range(offset,len(table),25)}
    assert len(targets) == 447120
    # A solver step rotates the result back to corner zero. Each such
    # rotation preserves the alternating classes and costs no move.
    steps = []
    for m in range(16):
        f = 4+m//2 if m < 8 else 7-m//2
        j = move(faces[f]+("'" if m%2 else ""))
        p, = [apply(rows[j],r) for r in rows[16:] if all(rows[j][r[i]] == i for i in range(4))]
        assert {p[i] for i in A} == set(A)
        steps.append(p)
    r,k,_,perm,col = next(a for a in action() if not a[2])
    expected = source.read_bytes().splitlines()
    todo = set(expected)
    assert len(todo) == len(expected)
    pending = Path(prefix+'.starts').read_bytes()
    for line in pending.splitlines():
        todo.remove(line)
    hist = Counter()
    shallow = Path(prefix+'.shallow').read_bytes()
    for line in shallow.splitlines():
        slot,raw,other,cfg,d,*word = line.split()
        todo.remove(slot+b' '+raw)
        assert len(raw) == 72 and len(word) == int(d) <= 9
        s = project([u-48 for u in raw])
        for m in map(int,word):
            assert 0 <= m < 16
            s = apply(s,steps[m])
        t = bytes(perm(s)).translate(col)
        key = apply(t,[*range(24,36),*A])
        assert key in targets, (slot,raw,word)
        hist[len(word)] += 1
    assert not todo
    print('exchange',r,k,'targets',len(targets),'shallow',sum(hist.values()),sorted(hist.items()))
    print('shallow sha256',sha256(shallow).hexdigest())
    print('residual',len(pending.splitlines()),'sha256',sha256(pending).hexdigest())


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('prefix')
    a = p.parse_args()
    assert __debug__
    check(a.source,a.prefix)
