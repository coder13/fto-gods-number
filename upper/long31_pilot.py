"""Compare detours on stratified samples of long misses. No proof uses these estimates."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re
import struct

import long31 as core
from long31 import LABELS, SHAPES

K = 4096
N = K*len(LABELS)
M = 369600
ABSENT = (1 << 64)-1


def frontier(path, shape):
    raw = path.read_bytes()
    *hdr, n = struct.unpack_from('<6I', raw)
    assert hdr == [0x31465242, shape, 0, M, 22]
    off = 24
    rows = {}
    for _ in range(81):
        q, k = struct.unpack_from('<2I', raw, off)
        assert q < 37260 and q not in rows
        off += 8
        rows[q] = list(struct.unpack_from(f'<{k}Q', raw, off))
        off += k*8
    assert off == len(raw) and sum(map(len, rows.values())) == n
    return rows


def labels(data):
    return {int(m[1]): list(map(int, m[2].split())) for line in core.read(data, 'bases')
            if (m := re.fullmatch(r'labels (\d+) (.*)', line))}


def collect(source, data):
    label = labels(data)
    out = []
    for s in SHAPES:
        root = source/f's{s}'
        start = frontier(root.with_suffix('.brf'), s)
        end = frontier(root.with_suffix('.end'), s)
        assert list(start) == list(end)
        plans = struct.unpack(f'<{N}Q', root.with_suffix('.bin').read_bytes())
        hist = {j: [0]*8 for j in LABELS}
        pos = 0
        for j, (q, rows) in zip(label[s], start.items(), strict=True):
            missing = []
            for row in rows:
                code = plans[pos]
                pos += 1
                if code == ABSENT:
                    missing.append(row)
                    hist[j][7] += 1
                else:
                    d = code >> 44 & 15
                    assert 1 <= d <= 7 and code >> 48 < 37260
                    hist[j][d-1] += 1
            assert missing == end[q]
        assert pos == N
        search = root.with_suffix('.search').read_text().splitlines()
        replay = root.with_suffix('.replay').read_text().splitlines()[-1]
        hashes = {ext: hashlib.sha256(root.with_suffix('.'+ext).read_bytes()).hexdigest()
                  for ext in ('brf','end','bin')}
        out.append(dict(shape=s, hashes=hashes, search=search, replay=replay, hist=hist))
    return json.dumps(out, indent=1)+'\n'


def check(records):
    assert [r['shape'] for r in records] == SHAPES
    all_hist = {}
    for r in records:
        s, search = r['shape'], r['search']
        assert set(r['hashes']) == {'brf','end','bin'}
        assert all(re.fullmatch('[0-9a-f]{64}', x) for x in r['hashes'].values())
        assert search[0] == f'shape {s} from 0 through 7 rows {N}'
        assert set(map(int, r['hist'])) == set(LABELS)
        hits = Counter()
        for j in LABELS:
            row = all_hist[s,j] = r['hist'][str(j)]
            assert len(row) == 8 and sum(row) == K and min(row) >= 0
            hits.update({i+1: n for i,n in enumerate(row)})
        pending = N
        assert len(search) == 9
        for d, line in enumerate(search[1:]):
            n, p = map(int, re.fullmatch(
                rf'depth {d} covered (\d+) open (\d+) probes \d+ elapsed [\d.]+', line).groups())
            assert n == hits[d] and pending == n+p
            pending = p
        assert pending == hits[8]
        lengths, = re.fullmatch(
            rf'initial {N} verified {N-pending} remaining {pending} lengths \[([\d, ]+)\]',
            r['replay']).groups()
        totals = list(map(int, lengths.split(', ')))
        assert len(totals) == 23 and sum(totals)+pending == N
    return all_hist


def report(data, records):
    sample = check(records)
    with redirect_stdout(io.StringIO()):
        exact, zeta = core.subsets(data)
        slots, tails, _, _ = core.profiles(data, core.previous()[-1])
    total = N*len(SHAPES)
    unresolved = sum(row[-1] for row in sample.values())
    print('sample',total,'verified',total-unresolved,'open',unresolved)
    print('depth hits', *(sum(row[i] for row in sample.values()) for i in range(7)))
    print('label available forced normalized peak sampleOpen estOpen5 estOpen7')
    details = {}
    for j in LABELS:
        counts = {s: tails[s,j][0] for s in SHAPES}
        available = core.P-zeta[core.ALL ^ core.BITS[j]]
        assert available == sum(n for mask,n in exact.items() if mask & core.BITS[j])
        misses = sum(counts.values())
        observed = sum(sample[s,j][-1] for s in SHAPES)
        def estimate(d):
            return Fraction(sum(counts[s]*sum(sample[s,j][d:]) for s in SHAPES), K)
        details[j] = available, misses, estimate(7)
        print(j, available, exact[core.BITS[j]], misses, max(counts.values()), observed,
              round(estimate(5)), round(estimate(7)))
    print('best availability per normalized miss',
          *sorted(LABELS,key=lambda j: Fraction(details[j][1],details[j][0])))
    print('best availability per estimated survivor',
          *sorted(LABELS,key=lambda j: details[j][2]/details[j][0]))
    print('all normalized', sum(d[1] for d in details.values()))
    selected = (17, 21, 23)
    reached = sum(n for m,n in exact.items() if any(m & core.BITS[j] for j in selected))
    wanted = sum(details[j][1] for j in selected)
    early = sum(sum(sample[s,j][:5]) for s in SHAPES for j in selected)
    print('three labels', *selected, 'reach', reached, 'normalized', wanted,
          'sample', len(selected)*N, 'through5', early, 'later', len(selected)*N-early)
    print('packed input plus results at eight bytes per row', 8*wanted,
          'largest shape', max(sum(tails[s,j][0] for j in selected) for s in SHAPES))


def main():
    if not __debug__:
        raise SystemExit('enable assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, default=core.HERE/'results/long31')
    p.add_argument('--collect', type=Path)
    args = p.parse_args()
    if args.collect:
        path = args.collect/'long31-sample.json'
        text = collect(args.collect, args.data)
        check(json.loads(text))
        with path.open('x') as f:
            f.write(text)
    else:
        path = args.data/'long31-sample.json'
    report(args.data, json.loads(path.read_text()))


if __name__ == '__main__':
    main()
