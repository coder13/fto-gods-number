"""Reconcile independently replayed label-7 passes and charge unfinished shapes.

Run after the label_front --check-zero pass. A missing replay means the last
audited depth still applies. Every previous depth-three contribution is read
from the original per-edge histogram, without assuming uniformity of shifts.
"""
import argparse
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import re

import corner_tail as ct
import label_choice as lc
import label_verify as lv


def collect(src, dest):
    dest.mkdir(parents=True, exist_ok=True)
    (dest/'seven-front.log').write_text((src/'front.log').read_text())
    with (dest/'seven-replay.log').open('w') as out:
        for s in lv.SHAPES:
            x = src/f's{s}'
            if not x.with_suffix('.primary').exists():
                continue
            print('batch', s, file=out)
            for end in ('.gpu2' if x.with_suffix('.gpu2').exists() else '.log',
                        '.replay', '.primary', '.sha256'):
                print(x.with_suffix(end).read_text(), end='', file=out)
            if x.with_suffix('.r6').is_file() and 'initial ' in x.with_suffix('.r6').read_text():
                for end in ('.t6', '.r6'):
                    print(x.with_suffix(end).read_text(), end='', file=out)
                for end in ('.cut', '.b6', '.c6'):
                    path = x.with_suffix(end)
                    print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name, sep='  ', file=out)


def update(root, trial):
    front = (trial/'seven-front.log').read_text()
    assert front.startswith('label 7 check_zero 1 threads ')
    data = (root/'third.log').read_text()
    labels = (root/'choice-offsets.log').read_text()
    logs = (trial/'seven-replay.log').read_text().split('batch ')
    batches = {int(log.splitlines()[0]): log for log in logs[1:]}
    assert not logs[0] and len(batches) == len(logs)-1 and batches.keys() <= set(lv.SHAPES)
    assert [int(s) for s in re.findall(r'^shape (\d+) weight ', front, re.M)] == list(lv.SHAPES)
    direct = total = before = after = tested = done = 0
    for s in lv.SHAPES:
        weight, active, all_miss, n = map(int, re.findall(
            rf'^shape {s} weight (\d+) positive (\d+) all (\d+) selected (\d+) elapsed ',front,re.M)[0])
        assert f'shape {s} weight {weight} positive {active} open {all_miss} ' in data
        offset, = re.findall(rf'^offsets {s} (.*)$',front,re.M)
        indices = [int(pair.split('=')[0]) for pair in offset.split()]
        row, = re.findall(rf'^shape {s} {weight} ([\d ]+)$',labels,re.M)
        assert len(indices) == 9 and indices == [i for i,x in enumerate(row.split()) if x == '7']
        edge, = re.findall(rf'^edge {s} ([\d ]+)$',data,re.M)
        sizes = list(map(int,edge.split()))
        assert len(sizes) == 81 and 0 <= n <= all_miss
        initial = sum(sizes[j] for j in indices)
        direct += n
        total += n*weight
        left = initial
        depth = 3
        if s in batches:
            log = batches[s]
            gpu = f'ring {s} keys [0,369600) budget 22 input {n}' in log.splitlines()
            cpu = f'shape {s} from 0 through 5 rows {n}' in log.splitlines()
            assert gpu != cpu
            stages = re.findall(r'^depth (\d+) covered (\d+) open (\d+) ',log,re.M)
            assert len(stages) in (6,7)
            left = n
            for j,(d,c,r) in enumerate(stages):
                assert int(d) == j and left == int(c) + int(r)
                left = int(r)
                if j == 3:
                    assert left == initial
                if j == 5:
                    at5 = left
            replays = [lv.replay(t) for t in log.splitlines() if t.startswith('initial ')]
            assert replays[0][:2] == (n,at5)
            assert f'shape {s} initial {n} after5 {at5} traced 0 remaining {at5}' in log.splitlines()
            hashes = re.findall(rf'^[\da-f]{{64}}  s{s}\.(\w+)$', log, re.M)
            expected = ['brf', 'gbin', 'gend'] if gpu else ['brf', 'bin', 'end']
            assert len(replays) == len(stages)-5
            if len(stages) == 7:
                deep_gpu = f'ring {s} keys [0,369600) budget 22 input {at5}' in log.splitlines()
                assert (f'shape {s} from 6 through 6 rows {at5}' in log.splitlines()) != deep_gpu
                if deep_gpu:
                    assert 'including paths containing a return of length 6 to 9' in log.splitlines()
                assert replays[1][:2] == (at5,left)
                expected.extend(['cut', 'b6', 'c6'])
                fingerprints = re.findall(rf'^([\da-f]{{64}})  s{s}\.\w+$', log, re.M)
                assert fingerprints[2] == fingerprints[3]
            assert hashes == expected
            depth = len(stages)-1
            tested += n
            done += n-left
        # The already solved shape 1 was excluded in the previous bound.
        if s!=1:
            before += weight*initial
            after += weight*left
        print('shape', s, 'weight', weight, 'direct', n, 'depth3', initial,
              'checkedThrough', depth, 'unresolved', left, 'charged', weight*left if s!=1 else 0)
    assert f'label 7 offsets 1944 entries {288*81*369600*960} weighted {total}' in front.splitlines()
    assert direct==1045159812 and total==19984204608 and before==355774224
    print('replayed batches',len(batches),'checked',tested,'verified',done,
          'remaining in these batches',tested-done)
    print('weighted label 7 before',before,'after',after)
    return after


def run(root,trial,lean):
    with redirect_stdout(io.StringIO()):
        lv.check(root)
        a = ct.lift_join(root,ct.matrix(root),eight=True)
        hist = ct.histograms(root,False)
        mass = lc.costs(root,hist)
        values,exact = lc.populations(root)
        hist[2] = lc.normalized(root,hist[2])
        hist[3] = lc.normalized(root,hist[3],21)
    _,entries = ct.allocate(a,hist,(1,2,3))
    prior = lc.choose(values, exact, mass)[0]
    mass[7] = update(root,trial)
    best,assigned = lc.choose(values,exact,mass)
    price = lambda x: sum(min(x,v) if i==1 else v for i,_,_,_,v in entries)
    assert int(price(prior)) == 4782743065920061166
    cost = price(best)
    assert cost<=price(prior)
    full,frac = divmod((ct.SIZE-int(cost))*10**10//ct.SIZE,10**8)
    print('31 turns  outside at most', f'{int(cost):,}', 'within at least', f'{full}.{frac:08d}%')
    print('reduction in upper count', int(price(prior))-int(cost))
    if lean:
        lc.lean(lean,assigned,mass,best,entries,cost,hist[2].index(0))
        text = lean.read_text().replace('upper/label_choice.py','upper/seven31.py')
        text = text.replace('namespace Fto.LabelChoice\n','namespace Fto.LabelChoice.Seven\n')
        text = text.replace('end Fto.LabelChoice\n','end Fto.LabelChoice.Seven\n')
        lean.write_text(text.replace('#print axioms Fto.LabelChoice.', '#print axioms Fto.LabelChoice.Seven.'))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original',type=Path,default=Path(__file__).resolve().parent/'results/repair')
    parser.add_argument('--trial',type=Path,default=Path(__file__).resolve().parent/'results/mixed31')
    parser.add_argument('--collect',type=Path)
    parser.add_argument('--lean',type=Path)
    args = parser.parse_args()
    if args.collect:
        collect(args.collect,args.trial)
    run(args.original,args.trial,args.lean)
