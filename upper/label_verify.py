"""Reconcile the label-eight runs and generate a 22-turn Lean replay.

Use --collect on the directory containing the individual eight-* runs.
For ordinary verification only the checked-in logs and gzip are needed.
The census and the map from solver representatives to stickers are external.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import gzip
from hashlib import sha256
from pathlib import Path
import re

from repair_verify import verified_records
from sliced import batch


SHAPES = (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 19)
SHA = 'afa629d6d44a160666dafe9e3b0c0962c03b0d212f0e726fb0291f9cc1847769'
COUNT = 5890


def collect(data):
    with (data/'eight-repairs.log').open('w') as output:
        for s in SHAPES:
            print('batch', s, file=output)
            for name in ('log', 'replay', 'tail', 't10', 'cutlog', 'proof', 'sha256'):
                path = data/f'eight-{s}.{name}'
                if name in ('tail', 't10') and not path.is_file():
                    continue
                print(path.read_text(), end='', file=output)
    raw = b''.join((data/f'eight-{s}.tsv').read_bytes() for s in SHAPES)
    assert sha256(raw).hexdigest() == SHA
    (data/'eight.tsv.gz').write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))


def replay(line):
    match = re.fullmatch(r'initial (\d+) verified (\d+) remaining (\d+) lengths \[([\d, ]+)\]', line)
    n, done, pending = map(int, match.groups()[:3])
    lengths = list(map(int, match[4].split(', ')))
    assert len(lengths) == 23 and sum(lengths) == done and n == done+pending
    return n, pending, lengths


def check(data):
    def read(name):
        return (data/f'eight-{name}.log').read_text()
    assert read('patterns').splitlines() == [
        'checked 12 frames x 960 corners and 8870400 symmetry ranks',
        'checked 52488 normalizers on 37260 representatives',
        'label 8 native patterns 7776',
        'checked 447120 physical patterns, 209952 short, 5520 lift fibres']
    audit = read('audit').splitlines()
    assert audit.count('matched 7776 patterns across 288 frames') == 2
    assert 'seed 8 lifts ' + ' '.join(map(str, range(81))) in audit
    assert 'verified 1809216 labelled moves, 2434624 line preimages and 117934080 ordered triples' in audit
    front, zero = read('front'), read('zeros')
    assert front.startswith('label 8 check_zero 0 threads ')
    assert zero.startswith('label 8 zero_only 1 threads ')
    offsets = re.findall(r'^offsets (\d+) (.*)$', front, re.M)
    assert offsets == re.findall(r'^offsets (\d+) (.*)$', zero, re.M)
    assert [int(s) for s, _ in offsets] == list(SHAPES)
    third = (data/'third.log').read_text()
    raw = gzip.decompress((data/'eight.tsv.gz').read_bytes())
    assert sha256(raw).hexdigest() == SHA
    lines = raw.decode('ascii').splitlines()
    records = verified_records(lines, COUNT)
    steps = [0]*11
    sizes = [0]*11
    zero_mass = total = base = checked = 0
    logs = read('repairs').split('batch ')[1:]
    assert len(logs) == len(SHAPES)
    print('shape weight direct-misses after3 after5 after7 after8 after9 after10')
    for (s, selected), log in zip(offsets, logs):
        s = int(s)
        assert int(log.splitlines()[0]) == s
        shift = [int(t.split('=')[0]) for t in selected.split()]
        assert len(set(shift)) == len(shift) == 3 and min(shift) >= 0 and max(shift) < 81
        fields, = re.findall(rf'^shape {s} weight (\d+) positive (\d+) all (\d+) selected (\d+) elapsed ', front, re.M)
        weight, partial, all_open, n = map(int, fields)
        assert weight == (8 if s in (1,10,19) else 24)
        complete, = re.findall(rf'^zero {s} keys (\d+) elapsed ', zero, re.M)
        assert int(complete) + partial == 369600
        zero_mass += 3 * weight * int(complete) * 11520
        total += 3 * weight * 369600 * 11520
        assert f'shape {s} weight {weight} positive {partial} open {all_open} ' in third
        distribution, = re.findall(rf'^edge {s} ([\d ]+)$', third, re.M)
        by_edge = list(map(int, distribution.split()))
        assert len(by_edge) == 81
        stages = re.findall(r'^depth (\d+) covered (\d+) open (\d+) probes ', log, re.M)
        assert 8 <= len(stages) <= 11
        pending = n
        after = []
        for d, (idx, done, rest) in enumerate(stages):
            assert int(idx) == d and int(done) + int(rest) == pending > 0
            pending = int(rest)
            steps[d] += int(done)
            sizes[d] += weight * int(done)
            after.append(pending)
        assert pending == 0 and sum(by_edge[e] for e in shift) == after[3]
        after += [0]*(11-len(after))
        large, small = (replay(row) for row in log.splitlines() if row.startswith('initial '))
        assert large[:2] == (n, after[7]) and small[:2] == (after[5], 0)
        assert f'shape {s} initial {n} after5 {after[5]} traced {after[5]} remaining 0' in log.splitlines()
        assert Counter(len(w) for _, w, _ in records[base:base+after[5]]) == Counter(dict(enumerate(small[2])))
        base += after[5]
        checked += n
        print(s, weight, n, *(after[i] for i in (3,5,7,8,9,10)))
    assert total == 96 * 81 * 369600 * 960 == 2759049216000
    assert f'label 8 offsets 648 entries {total} weighted {zero_mass}' in zero.splitlines()
    assert f'label 8 offsets 648 entries {total} weighted {sum(sizes)}' in front.splitlines()
    assert sum(steps) == checked == 374265585 and sum(sizes) == 7167960104
    assert sum(steps[6:]) == base == COUNT and sum(steps[8:]) == 139
    print('cleared at depths 0..10', steps)
    print('weighted by shape', sizes)
    print('complete keys', zero_mass, 'direct hits on partial keys', total-zero_mass-sum(sizes),
          'repairs', sum(sizes), 'total', total)
    print('sparse words', base, 'sha256', sha256(raw).hexdigest())
    return records


def emit(records):
    print('''import Fto.Sliced
import Fto.Orbit
-- Generated by upper/label_verify.py
namespace Fto.Sliced.LabelEight
set_option maxHeartbeats 100000000
set_option maxRecDepth 8192''')
    batch(sorted(records), 'late')
    print('''
theorem count : late.count = 5890 := by decide +kernel

def listed (s : State) := ∃ i : Fin late.count, s = lane late.start i.val

theorem solved : ∀ s, Orbit.From listed s → within s 22 := by
  apply Orbit.expand
  rintro _ ⟨i,rfl⟩
  have ok := lateChecked
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at ok
  exact weaken (replayBound late ok.2 i) (by decide +kernel)

end Fto.Sliced.LabelEight
#print axioms Fto.Sliced.LabelEight.solved''')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable Python assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path, nargs='?', default=Path(__file__).resolve().parent/'results/repair')
    parser.add_argument('--collect', action='store_true')
    parser.add_argument('--lean', type=Path)
    args = parser.parse_args()
    if args.collect:
        collect(args.data)
    accepted = check(args.data)
    if args.lean:
        with args.lean.open('w') as output, redirect_stdout(output):
            emit(accepted)
