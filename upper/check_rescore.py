"""Audit the two-budget rescore totals and compute the nonzero family split.

From data/upper with anchors.bin and the earlier results present, run
python3 -B ../../upper/check_rescore.py rescore9.log [rescore10.log].
"""
from collections import Counter, defaultdict
from pathlib import Path
import sys

from families import M, corner, families, orbits


def fields(row):
    assert row[::2] == ['keys','full22','full23','missing22','missing23',
                        'select22','select23','extend22','extend23']
    n = list(map(int, row[1::2]))
    assert len(n) == 9 and all(x >= 0 for x in n)
    keys, a, b, x, y, s, t, u, v = n
    assert a <= b <= keys and y <= x <= (keys-a)*corner*81
    assert keys-b <= y <= (keys-b)*corner*81
    assert t <= s <= x and v <= u <= x and max(t, v) <= y
    return Counter(dict(zip(row[::2], n)))


def weighted(c, w):
    return Counter({k: v*w for k,v in c.items()})


def audit(path):
    name = path.stem.removeprefix('rescore')
    report = Path(f'orbit{name}-16-families.log').read_text().splitlines()
    lines = iter(path.read_text().splitlines())
    assert next(lines) == 'input ' + report[0]
    assert next(lines).startswith('ring IDs ')
    summary = next(lines).split()
    assert summary[::2] == ['partial_keys_checked','retained_witnesses']
    raw = defaultdict(Counter)
    hist = defaultdict(Counter)
    rings = list(orbits())
    partial = 0
    for i, (mask, w, _) in enumerate(rings):
        ring = Counter()
        prev = -1
        while True:
            r = next(lines).split()
            assert r[:4] == ['solver_ring',str(i),'weight',str(w)]
            if r[4] == 'total':
                assert fields(r[5:]) == ring and ring['keys'] == M
                break
            depth = int(r[5])
            assert r[4] == 'depth' and prev < depth <= 17
            prev = depth
            f = fields(r[6:])
            if depth <= 12:
                assert f['missing23'] == 0
            if depth == 17:
                assert f['missing23'] == f['keys']*81*corner
            else:
                partial += f['keys']-f['full22']
            ring += f
            hist[depth] += weighted(f, w)
        raw[mask] += ring
        raw[mask,'weighted'] += weighted(ring, w)
    assert partial == int(summary[1]) and partial <= int(summary[3]) <= 96*partial
    for d in range(18):
        r = next(lines).split()
        assert r[:3] == ['weighted','depth',str(d)] and fields(r[3:]) == hist[d]
    for tag, counts in [('unweighted',sum((raw[m] for m in families), Counter())),
                        ('weighted',sum(hist.values(),Counter()))]:
        r = next(lines).split()
        assert r[:2] == [tag,'total'] and fields(r[2:]) == counts
    assert next(lines, None) is None
    print(report[0])
    for m, line in zip(families, report[1:4]):
        r = line.split()
        assert int(r[1]) == m.bit_count()
        v = raw[m,'weighted']
        assert [int(r[k]) for k in (3,5,9,11,13)] == [
            v['keys']*81*corner, v['missing22'], v['extend22'], raw[m]['full22'], raw[m]['keys']]
    for tag, masks in [('zero',[1]),('short',[526334]),('long',[133691392]),
                       ('nonzero',families[1:])]:
        v = sum((raw[m] for m in masks),Counter())
        w = sum((raw[m,'weighted'] for m in masks),Counter())
        print(tag, 'keys',v['keys'],'full22',v['full22'],'full23',v['full23'],
              'open23',v['keys']-v['full23'],'starts',w['keys']*81*corner,
              'left22',w['missing22'],'left23',w['missing23'])


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        audit(Path(arg))
