"""Check representative lists on the native 60-site model.

Run from data/upper after exporting the selected bases and representatives.
All data compared below are actual byte strings or integer indices. The
selection of non-corner bases is an external input.
"""
import sys
from collections import deque
from operator import itemgetter
from pathlib import Path
from convert import initial, project, rows
from sym import generators


def corners():
    queue = deque([initial[:24]])
    found = set(queue)
    while queue:
        x = queue.popleft()
        for perm in rows[:16]:
            y = bytes(x[j] for j in perm[:24])
            if y not in found:
                queue.append(y)
                found.add(y)
    assert len(found) == 11520
    ids = {x: i for i, x in enumerate(sorted(x for x in found if x[:4] == initial[:4]))}
    assert len(ids) == 960
    return ids


def transformations():
    identity = bytes(range(60))
    queue = deque([(identity, identity)])
    group = set(queue)
    while queue:
        p, c = queue.popleft()
        for q, d, _, _ in generators:
            y = (bytes(p[i] for i in q), bytes(d[i] for i in c))
            if y not in group:
                queue.append(y)
                group.add(y)
    assert len(group) == 576
    return [(itemgetter(*p[:24]), itemgetter(*(i-24 for i in p[24:])), c+bytes(196))
            for p, c in sorted(group)]


def join(first, second, dest, overlap):
    a,b=(set(Path(p).read_text().splitlines()) for p in (first,second))
    assert len(a & b)==overlap
    Path(dest).write_text(''.join(s+'\n' for s in sorted(a|b)))


def main():
    mode=sys.argv[1] if len(sys.argv)>1 else 'extended'
    if mode=='combined':
        join('bases.txt','thin-bases.txt','combined-bases.txt',144)
        join('extended.txt','thin-reps.txt','combined.txt',2928)
        extra=set(Path('thin-reps.txt').read_text().splitlines())-set(Path('extended.txt').read_text().splitlines())
        assert len(extra)==56714
        Path('remaining.txt').write_text(''.join(s+'\n' for s in sorted(extra)))
    infile,repfile,num,expected={
        'extended':('bases.txt','extended.txt',4980,100540),
        'thin':('thin-bases.txt','thin-reps.txt',2952,59642),
        'combined':('combined-bases.txt','combined.txt',7788,157254),
        'short-eleven':('far-bases.txt','far.txt',59964,1206466),
        'short-one':('one-bases.txt','one.txt',32544,651488)
    }[mode]
    bases = {}
    for raw in Path(infile).read_text().splitlines():
        x = project(list(map(int, raw)))
        assert x[:24] == initial[:24] and x[24:] not in bases
        bases[x[24:]] = len(bases)
    assert len(bases) == num
    if mode == 'short-one':
        old = Path('far-bases.txt').read_text().splitlines()
        assert len(old) == 59964
        assert all(project(list(map(int, raw)))[24:] not in bases for raw in old)
    ids, transforms = corners(), transformations()
    changes = {}
    for x in ids:
        valid = []
        for head, tail, col in transforms:
            y = bytes(head(x)).translate(col)
            if y[:4] == initial[:4]:
                valid.append((ids[y], tail, col))
        assert len(valid) == 48
        changes[x] = valid
    seen = bytearray(len(bases)*len(ids))
    data = Path(repfile).read_text().splitlines()
    assert len(data) == expected
    for line in data:
        raw, size = line.split()
        x = project(list(map(int,raw)))
        tail = x[24:]
        images = {960*bases[bytes(perm(tail)).translate(col)] + c
                  for c,perm,col in changes[x[:24]]}
        assert len(images) == int(size)
        for index in images:
            assert not seen[index]
            seen[index] = 1
    assert len(seen) == num*960 and all(seen)
    print('canonical corner arrangements',len(ids))
    print('non-corner configurations',len(bases))
    print('native transformations',len(transforms))
    print('distinct orbits',len(data))
    print('distinct canonical positions',sum(seen))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("checks require assertions")
    main()
