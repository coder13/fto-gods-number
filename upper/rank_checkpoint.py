"""Reconcile contiguous short, all-shape and pointwise rank-ten batches.

Run in data/upper. Without --recheck this verifies the partition and hashes
every receipt file used for the cumulative tally. With --recheck it first
reconstructs the local per-stage ledgers from raw plan, count, capture and
refinement data, checking that the resulting pass/open files agree exactly.
It does not rerun the CUDA kernels or verify the underlying 22-turn table.
"""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess as sp
import time

import all_blocks as all_shapes
import refine_blocks as refine
import uniform_blocks as short


def batches(until):
    i = 0
    while i < until:
        j = {0: 2, 26: 33}.get(i, min(766, i + 8))
        assert j <= until, 'stop at a complete all-shape batch'
        yield i, j
        i = j


def results(first, stop, recheck, output):
    group = f'{first}-{stop}'
    done = all_shapes.file(group, 'done')
    left = all_shapes.file(group, 'left')
    expected = [s for i in range(first,stop) for s in short.block(i)]
    good = done.read_bytes()
    pending = left.read_bytes()
    passed = list(map(int,good.split()))
    unresolved = list(map(int,pending.split()))
    assert len(expected) == len(set(expected))
    assert sorted(passed + unresolved) == sorted(expected)
    if recheck:
        log = StringIO()
        with redirect_stdout(log):
            for i in range(first, stop):
                short.validate(i)
                before = [short.path(i,s).read_bytes() for s in ('passed','open')]
                refine.validate(i,10000,compare=True)
                assert before == [short.path(i,s).read_bytes() for s in ('passed','open')]
            slots, accepted = all_shapes.inputs(first, stop)
            if slots:
                all_shapes.audit(group,slots,accepted,200000,compare=True)
            else:
                assert sorted(accepted) == passed and not unresolved
            assert good == done.read_bytes() and pending == left.read_bytes()
        print(log.getvalue(),end='',file=output)
    assert not good or good.endswith(b'\n')
    print(group,'passed',len(passed),sha256(good).hexdigest(),
          'open',len(unresolved),sha256(pending).hexdigest(),flush=True)
    return good,pending,len(passed),len(unresolved)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--until',type=int,required=True)
    parser.add_argument('--recheck',action='store_true')
    parser.add_argument('--wait',type=int,default=0,
                        help='maximum seconds to wait for each completed group')
    args = parser.parse_args()
    assert __debug__ and 0 < args.until <= 766 and args.wait >= 0
    prefix = f'checkpoint{args.until-1:03}'
    temp = Path(prefix+'.incomplete')
    final = Path(prefix+'.passed')
    needed = Path(prefix+'.open')
    counts = [0,0]
    digest = sha256()
    with temp.open('wb') as out, needed.open('wb') as residual:
        log = Path(prefix+'.recheck').open('w') if args.recheck else None
        try:
            for a,b in batches(args.until):
                if args.wait:
                    deadline = time.monotonic() + args.wait
                    while not all_shapes.file(f'{a}-{b}', 'done').is_file():
                        if time.monotonic() > deadline:
                            raise TimeoutError(f'waiting for {a}-{b}')
                        time.sleep(5)
                good,pending,n,m = results(a,b,args.recheck,log)
                out.write(good)
                residual.write(pending)
                digest.update(good)
                counts[0] += n
                counts[1] += m
        finally:
            if log:
                log.close()
    assert sum(counts) == min(short.N, short.WIDTH * args.until)
    print('blocks',args.until,'passed',counts[0],'open',counts[1],
          'passed sha256',digest.hexdigest(),flush=True)
    # uniform-mass checks global membership, duplicate IDs and orbit totals.
    sp.run([short.BIN.parent/'uniform-mass',temp],check=True)
    temp.replace(final)


if __name__ == '__main__':
    main()
