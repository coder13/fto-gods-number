"""Select the seven-step survivors on three labels and check the late words."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct

import long31_pilot as pilot
from long31 import SHAPES, HERE

PICKS = (17,21,23)
DATA = HERE / 'results/long31'


def cut(src):
    labels = pilot.labels(DATA)
    records = json.loads((src/'long31-sample.json').read_text())
    hist = pilot.check(records)
    data = dict()
    for r in records:
        s = r['shape']
        raw = src/f's{s}.end'
        assert r['hashes']['end'] == sha256(raw.read_bytes()).hexdigest()
        rows = pilot.frontier(raw, s)
        out = {}
        seen = Counter()
        for j, (q, points) in zip(labels[s], rows.items(), strict=True):
            out[q] = points if j in PICKS else []
            seen[j] += len(points)
        assert all(seen[j] == hist[s,j][-1] for j in pilot.LABELS)
        data[s] = out
    return data


def as_keys(data):
    for s, groups in data.items():
        for q, points in groups.items():
            for point in points:
                yield s, (q, point >> 32, point & 0xffffffff)


def select(src):
    data = cut(src)
    assert sum(1 for _ in as_keys(data)) == 110
    for _, key in as_keys(data):
        print(*key)



def table(path):
    rows = {}
    for line in path.read_text().splitlines():
        q,c,b,*rest = map(int, line.split())
        assert (q,c,b) not in rows
        rows[q,c,b] = rest
    return rows


def prepare(src):
    """Reconcile the original sample, all late searches and auxiliary references."""
    late = {}
    stages = {}
    offsets = pilot.labels(DATA)
    records = json.loads((src/'long31-sample.json').read_text())
    for r in records:
        s = r['shape']
        root = src/f's{s}'
        for ext, digest in r['hashes'].items():
            assert digest == sha256(root.with_suffix('.'+ext).read_bytes()).hexdigest()
        front = pilot.frontier(root.with_suffix('.brf'), s)
        plans = struct.unpack(f'<{pilot.N}Q', root.with_suffix('.bin').read_bytes())
        pos = 0
        for j, (q, points) in zip(offsets[s], front.items(), strict=True):
            for x in points:
                plan = plans[pos]
                pos += 1
                if j not in PICKS or ((plan >> 44) & 15) <= 5:
                    continue
                key = q, x >> 32, x & 0xffffffff
                assert key not in late
                d = (plan >> 44) & 15
                late[key] = [] if plan == pilot.ABSENT else [d,plan ^ (d << 44)]
                stages[key] = [s,j,0 if plan == pilot.ABSENT else d]
        assert pos == pilot.N
    assert len(late) == 999
    pending = {key for key, t in late.items() if not t}
    assert pending == {k for _, k in as_keys(cut(src))} and len(pending) == 110
    for name, lo, hi in [('long',8,10), ('last',11,11), ('extra',0,8)]:
        rows = table(src/(name+'.out'))
        assert rows.keys() == pending
        for key, (depth, code, *more) in rows.items():
            if code == pilot.ABSENT:
                assert depth == 0 and not more
                continue
            assert lo <= depth <= hi
            if name == 'extra':
                k, score, word = map(int, (src/f'bridge{key[0]}.txt').read_text().split())
                assert [k, score] == more
                more.append(word)
                stages[key][2] = 'extra'
            else:
                assert not more
                stages[key][2] = depth
            late[key] = [depth, code, *more]
            pending.remove(key)
    assert len(pending) == 1
    with (src/'cert.in').open('w') as trace, (src/'cert.info').open('w') as meta:
        for key, row in late.items():
            print(*key, *row, file=trace)
            print(*stages[key], file=meta)


def verify(data, lean):
    from repair_verify import verified_records
    from sliced import batch
    info = [x.split() for x in (data/'long31-late.info').read_text().splitlines()]
    raw = gzip.decompress((data/'long31-late.tsv.gz').read_bytes()).decode().splitlines()
    assert len(info) == len(raw) == 999
    hist = pilot.check(json.loads((data/'long31-sample.json').read_text()))
    for s in SHAPES:
        for j in PICKS:
            found = Counter(z for a,b,z in info if (int(a),int(b)) == (s,j))
            assert found['6'] == hist[s,j][5] and found['7'] == hist[s,j][6]
            assert sum(found.values()) == sum(hist[s,j][5:])
    for s,j,z in info:
        assert int(j) in PICKS and int(s) in SHAPES and z != '0'
    records = verified_records(raw, 999)
    depths = Counter(z for _,_,z in info)
    assert [depths[str(i)] for i in range(6,12)] == [696,193,72,16,14,5]
    assert depths['extra'] == 2 and depths['fallback'] == 1
    print('late',len(raw),'verified',len(records),'open',0)
    for j in PICKS:
        h = Counter(z for _,b,z in info if int(b)==j)
        print('label', j, 'through5', pilot.N-sum(h.values()), 'late', sum(h.values()),
              'open', h['0'], 'stages', sorted(h.items()))
    if lean:
        with lean.open('w') as out, redirect_stdout(out):
            print('import Fto.Sliced\nimport Fto.Orbit\n')
            print('-- Generated by upper/long31_rare.py. Only the explicit words are replayed.')
            print('namespace Fto.Sliced.Long31Late\nset_option maxHeartbeats 100000000')
            print('set_option maxRecDepth 8192')
            batch(sorted(records), 'late')
            print(f'theorem count : late.count = {len(records)} := by decide +kernel')
            print('''
def listed (s : State) := ∃ i : Fin late.count, s = lane late.start i.val

theorem solved : ∀ s, Orbit.From listed s → within s 22 := by
  apply Orbit.expand
  rintro _ ⟨i,rfl⟩
  have ok := lateChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at ok
  exact weaken (replayBound late ok.2 i) (by decide +kernel)

end Fto.Sliced.Long31Late
#print axioms Fto.Sliced.Long31Late.solved''')


def bundle(src):
    stages = (src/'cert.info').read_text().splitlines()
    rows = (src/'cert.out').read_text().splitlines()
    assert len(rows) == len(stages) == 999
    index, = [i for i,line in enumerate(stages) if line.endswith(' 0')]
    digits, weight = rows[index].split()
    assert weight == '1' and len(digits) == 72
    rows[index] = digits
    from stickers32 import moves
    middle, word = (src/'inner.tsv').read_text().strip().split('\t')
    first, = [turn for turn, perm in moves().items()
              if ''.join(digits[k] for k in perm) == middle]
    assert len(word.split()) <= 21
    stages[index] = stages[index][:-1]+'fallback'
    rows[index] = digits+'\t'+first+' '+word
    (src/'long31-late.info').write_text('\n'.join(stages)+'\n')
    (src/'long31-late.tsv.gz').write_bytes(gzip.compress(('\n'.join(rows)+'\n').encode(),mtime=0))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable Python assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--select', type=Path)
    p.add_argument('--prepare', type=Path)
    p.add_argument('--bundle', type=Path)
    p.add_argument('--data', type=Path, default=DATA)
    p.add_argument('--lean', type=Path)
    args = p.parse_args()
    if args.select:
        select(args.select)
    elif args.prepare:
        prepare(args.prepare)
    elif args.bundle:
        bundle(args.bundle)
    else:
        verify(args.data,args.lean)
