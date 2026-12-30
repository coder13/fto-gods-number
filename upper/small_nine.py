"""Size the exact SmallNine certificate without enumerating the 2489² pairs.
Run python3 -B upper/small_nine.py from repository root.
"""
from pathlib import Path
from struct import iter_unpack
from audit_tails import coordinate, add, neg
from pair13 import corners, miss, support, diff, symmetries, inverse, prod, turns


def sym_actions():
    transforms = []
    generators = [bytes(turn(corners[0])) for turn in turns.values()]
    for s in symmetries():
        t = inverse(s)
        images = [generators.index(prod(s, prod(g, t))) for g in generators[:4]]
        edges = [sum((e // 3**k % 3 * (1 + j//4) % 3)*3**(j%4)
                     for k, j in enumerate(images)) for e in range(81)]
        assert len(set(edges)) == 81
        for p, es in miss.items():
            assert sorted(edges[e] for e in es) == miss[prod(s, prod(p, t))]
        transforms.append((s, t, edges))
    return transforms


def rows(transforms):
    seen = set()
    for d in corners:
        if d in seen:
            continue
        orbit = {}
        for i, (s, t, _) in enumerate(transforms):
            for swap, g in enumerate((d, inverse(d))):
                orbit.setdefault(prod(s, prod(g, t)), (i, swap))
        assert seen.isdisjoint(orbit)
        seen.update(orbit)
        buckets = [[] for _ in range(81)]
        for q in support:
            p = prod(d, q)
            for e in miss.get(p, ()):
                for f in miss[q]:
                    buckets[diff[e][f]].append(((p, e), (q, f)))
        yield d, orbit, buckets
    assert len(seen) == 11520


def records():
    data = Path(__file__).resolve().parents[1]/'data/upper/seven/new13-1-11.bin'
    with data.open('rb') as f:
        while buf := f.read(34*8192):
            yield from iter_unpack('<13sQQBI', buf)


def audit(table, transforms, ring):
    actions = []
    for s,t,edges in transforms:
        push = {(p,e): (prod(s,prod(p,t)), edges[e]) for p,es in miss.items() for e in es}
        actions.append((push, [edges.index(i) for i in range(81)]))

    def lookup(d,h):
        buckets, i, swap = table[d]
        push, pull = actions[i]
        bucket = buckets[pull[neg[h] if swap else h]]
        return [push[x[swap]] for x in bucket]

    # For the first pair use ref^-1 * other, so the first component
    # of each returned pair is in the reference frame.
    refs = {}
    done = 0
    for key,a,_,_,m in records():
        if ring and key[0] != ring:
            continue
        if m == 2489:
            refs[key] = (a,None)
            continue
        ref, old = refs[key]
        p,e = coordinate(ref)
        q,f = coordinate(a)
        if old is None:
            left = lookup(prod(inverse(p),q), diff[f][e])
        else:
            d,h = prod(inverse(q),p), diff[e][f]
            left = [(u,g) for u,g in old if add[g][h] in miss.get(prod(d,u),())]
        assert len(left) == m
        if not m:
            done += 1
            del refs[key]
        else:
            refs[key] = (ref,left)
    print('keys with verified empty intersection', done)
    if not ring:
        assert done == 554287


if __name__ == '__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--ring', type=int, choices=range(1,12))
    args = parser.parse_args()
    census = entries = reps = 0
    transforms = sym_actions()
    table = {}
    for d, orbit, buckets in rows(transforms):
        size = sum(map(len, buckets))
        census += len(orbit)*size
        entries += size
        reps += 1
        if args.audit:
            for g, (i, swap) in orbit.items():
                table[g] = (buckets,i,swap)
    assert census == 2489**2
    print('corner representatives', reps, 'buckets', 81*reps,
          'stored pairs', entries, 'expanded', census)
    if args.audit:
        audit(table, transforms, args.ring)
    else:
        print('candidate keys with zero reported residual', sum(m==0 for *_,m in records()))
