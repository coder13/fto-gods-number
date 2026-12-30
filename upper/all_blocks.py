"""Recheck open short-family slots, unfold their lifts, then test residual starts."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import os
import re
import subprocess as sp
import time

from uniform_blocks import BIN, DB, ROOT, path, block
from refine_blocks import ledger, validate


def file(group, suffix):
    return ROOT / f'a{group}.{suffix}'


def digest(p):
    h = sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def inputs(first, until):
    selected, passed = [], []
    for i in range(first, until):
        ok = list(map(int, path(i, 'passed').read_text().split()))
        pending = [int(line.split()[0]) for line in path(i, 'open').read_text().splitlines()]
        assert sorted(ok + pending) == sorted(block(i))
        selected.extend(pending)
        passed.extend(ok)
    assert len(set(selected + passed)) == len(selected) + len(passed)
    return selected, passed


def run(group, slots, remote, limit):
    def f(s):
        return file(group, s)
    env = dict(os.environ, RAYON_NUM_THREADS='1')
    f('slots').write_text(''.join(f'{s}\n' for s in slots))
    cmd = [BIN, '--db', DB, '--all-shapes']
    with f('prep').open('w') as out:
        sp.run(cmd + ['--plans', f('plans'), '--slots', f('slots')], env=env,
               stdout=out, check=True)
    src, fast, pairs = (f(s) for s in ['plans', 'fast', 'pairs'])
    if remote:
        host, directory = remote.split(':', 1)
        assert re.fullmatch(r'[a-zA-Z0-9_.@-]+', host) and not host.startswith('-')
        assert re.fullmatch(r'/[a-zA-Z0-9_./-]+', directory)
        sp.run(['scp', '-q', src, remote + '/'], check=True)
        call = (f'cd {directory} && echo "{digest(src)}  {src.name}" | sha256sum -c - >/dev/null'
                f' && ./full32 {src.name} fast >{fast.name}'
                f' && ./full32 {src.name} capture {fast.name} {limit} {pairs.name} >/dev/null'
                f' && sha256sum {fast.name} {pairs.name}')
        hashes = sp.check_output(['ssh', host, call], text=True).split()
        sp.run(['scp', '-q', remote + '/' + fast.name, remote + '/' + pairs.name,
                str(ROOT) + '/'], check=True)
        assert hashes == [digest(fast), fast.name, digest(pairs), pairs.name]
    else:
        with fast.open('w') as out:
            sp.run(['./full32', src, 'fast'], stdout=out, check=True)
        sp.run(['./full32', src, 'capture', fast, str(limit), pairs],
               stdout=sp.DEVNULL, check=True)
    with f('refined').open('w') as out, f('progress').open('w') as err:
        sp.run(cmd + ['--pairs', pairs, '--residual', f('starts')], env=env, stdout=out,
               stderr=err, check=True)
    with f('finish').open('w') as out, f('finish-progress').open('w') as err:
        if f('starts').stat().st_size:
            sp.run([BIN.parent / 'anchors', '--finish', f('starts')], env=env,
                   stdout=out, stderr=err, check=True)
        else:
            f('starts.open').write_bytes(b'')


def audit(group, slots, passed, limit, *, compare=False):
    def f(s):
        return file(group, s)
    n, good, tried, extra = validate(group, limit, path=file, slots=slots, family='all',
                                     failures=170783, cap=32, compare=compare)
    pending = [tuple(map(int, line.split())) for line in f('open').read_text().splitlines()]
    expected = [(s, t) for s, _, _, t in pending if t > 0]
    results = [tuple(map(int, l.split())) for l in f('finish').read_text().splitlines()]
    assert [(s, t) for s, t, _ in results] == expected
    assert all(0 <= u <= t for _, t, u in results)
    for suffix, tally in [('starts', dict(expected)),
                          ('starts.open', {s: u for s, _, u in results if u})]:
        counts = Counter()
        with f(suffix).open() as data:
            for line in data:
                assert re.fullmatch(r'[0-9]+ [0-7]{72}\n', line)
                counts[int(line.split()[0])] += 1
        assert dict(counts) == tally
    final = list(map(int, f('passed').read_text().split()))
    completed = [s for s, _, u in results if u == 0]
    final.extend(completed)
    left = [s for s, _, _, t in pending if t == -1] + [s for s, _, u in results if u]
    assert sorted(final + left) == sorted(slots)
    print('plans', digest(f('plans')), 'counts', digest(f('fast')))
    print('residual', sum(dict(expected).values()), 'sha256', digest(f('starts')),
          'misses', sum(u for _, _, u in results), 'finish sha256', digest(f('finish')))
    print('short', len(passed), 'all direct', n-tried-sum(t == -1 for *_, t in pending),
          'all refined', extra, 'pointwise', len(completed), 'passed', len(passed)+len(final),
          'open', len(left), 'total', len(passed)+n, flush=True)
    ledger(f('left'), ''.join(f'{s}\n' for s in left), compare)
    ledger(f('done'), ''.join(f'{s}\n' for s in sorted(passed + final)), compare)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--first', type=int, default=0)
    parser.add_argument('--until', type=int, required=True, help='exclusive block index')
    parser.add_argument('--limit', type=int, default=200000)
    parser.add_argument('--remote', help='host:/absolute/directory containing full32')
    parser.add_argument('--audit', action='store_true')
    parser.add_argument('--wait', action='store_true')
    args = parser.parse_args()
    assert 0 <= args.first < args.until and 0 < args.limit <= 16000000
    group = f'{args.first}-{args.until}'
    while args.wait and not path(args.until - 1, 'open').exists():
        time.sleep(5)
    slots, passed = inputs(args.first, args.until)
    if slots:
        if not args.audit:
            assert digest(Path(DB)) == '3ab463f800cbb3ccd78c7a721fd9f707150e3995a8e396d782611121dd9168dd'
            assert digest(Path(DB + '.partial')) == 'fcfd1982bf856737f31af4425b36e7a5a89e6d9a9cb5d4c4577c43029b664c50'
            run(group, slots, args.remote, args.limit)
        audit(group, slots, passed, args.limit)
    else:
        file(group, 'left').write_bytes(b'')
        file(group, 'done').write_text(''.join(f'{s}\n' for s in sorted(passed)))
        print('short', len(passed), 'open', 0)
