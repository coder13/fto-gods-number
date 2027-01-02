"""Compare all catalogue blocks on controls and count the selected edge rows."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from family_wave_blocks import controls, inputs
from model import require, tables
from run import fmt, ways

PIVOTS = Path('results/global-pivot-pairs.txt')


def pivot_keys():
    keys = [fmt(bytes.fromhex(k)) for k in PIVOTS.read_text().splitlines()]
    require(len(keys) == len(set(keys)) == 7455, 'pivot list changed')
    return keys


def stats(lines, log, keys, d=11, r=6):
    tag, leaves, groups, back, setup = log[0].split()
    require(tag == 'setup' and int(leaves) == ways(-1, d-r) and
            int(back) == sum(ways(-1, k) for k in range(r+1)), 'setup')
    widths, counts, descriptors, elapsed = [], [], [], []
    for line in log[1:]:
        tag, n, size, count, cached, sec = line.split()
        require(tag == 'batch', 'batch')
        widths.append(int(n))
        descriptors.append(int(size))
        counts.append(int(count))
        elapsed.append(float(sec))
    require(len(lines) == len(keys) == sum(widths), 'short output')
    totals = [0]*5
    for line, key in zip(lines, keys):
        tag, k, *row = line.split()
        require(tag == 'row' and k == key and len(row) == 5, 'wrong query')
        totals = [a+int(b) for a,b in zip(totals, row)]
    require(sum(counts) == totals[1], 'count mismatch')
    return dict(queries=len(keys), depth=d, suffix=r, prefixes=int(leaves),
                prefix_groups=int(groups), suffix_rows=int(back), setup_seconds=float(setup),
                batches=len(widths), width=max(widths), final_width=widths[-1],
                descriptors=sum(descriptors), max_descriptor_bytes=8*max(descriptors),
                seconds=round(sum(elapsed), 7), output_sha256=sha256(
                    ('\n'.join(lines)+'\n').encode()).hexdigest(),
                **dict(zip(['visits','paths','blocks','left','right'], totals)))


def catalogue(w, keys, width, d=11, r=6):
    result = subprocess.run([w/'catalog', w/'model', str(d), str(r), str(width), 'count'],
                            check=True, input=''.join(k+'\n' for k in keys), text=True,
                            capture_output=True)
    lines = result.stdout.splitlines()
    return stats(lines, result.stderr.splitlines(), keys, d, r), lines


def read_block(f):
    head = next(f)
    records = []
    for line in f:
        row = line.split()
        if row[0] == b'done':
            # Timing and block order are immaterial. Compare every half
            # including the frame and order of paths within the block.
            return head, sorted(records), row[1:-1]
        if row[0] == b'short':
            records.append(line)
        else:
            require(row[0] == b'block', 'unexpected header')
            records.append(line+b''.join(next(f) for _ in range(int(row[1])+int(row[2]))))
    raise ValueError('truncated block')


def compare(w, keys, width, d=11, r=6):
    summary, lines = catalogue(w, keys, width, d, r)
    for cmd, name, tail in [([str(width), 'expand'], 'catalog', ''), (['2'], 'blocks', ' -')]:
        with (w/(name+'.out')).open('wb') as f:
            start = perf_counter()
            p = subprocess.run([w/name, w/'model', str(d), str(r), *cmd],
                               input=''.join(k+tail+'\n' for k in keys).encode(),
                               stdout=f, stderr=subprocess.PIPE, check=True)
            summary[name+'_export_wall'] = round(perf_counter()-start, 7)
    with (w/'catalog.out').open('rb') as a, (w/'blocks.out').open('rb') as b:
        require(next(a).split()[:-1] == next(b).split()[:-1], 'different settings')
        for line in lines:
            actual = read_block(a)
            require(actual == read_block(b), 'different block')
            require(line.split()[2:] == [s.decode() for s in actual[-1][1:]], 'counts')
        require(not a.read(1) and not b.read(1), 'extra groups')
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pivots', action='store_true')
    args = p.parse_args()
    with TemporaryDirectory() as folder:
        w = Path(folder)
        (w/'model').write_bytes(tables())
        for name in ('catalog','blocks'):
            subprocess.run(['c++','-O3','-std=c++17','-Wall','-Wextra','-Werror',
                            f'family_wave_{name}.cpp','-o',w/name], check=True)
        for r in range(5):
            compare(w, ['0123456789ab','80614ba72953','4139678b20a5'], 2, 4, r)
        keys = inputs(2, list(controls()))[1].splitlines()
        result = {'controls': compare(w, keys, 16)}
        if args.pivots:
            keys = pivot_keys()
            result['pivots'], lines = catalogue(w, keys, 128)
            result['pivots']['source_sha256'] = sha256(PIVOTS.read_bytes()).hexdigest()
            result['audit'] = compare(w, keys[::59], 32)
            require(result['audit']['output_sha256'] == sha256(
                ('\n'.join(lines[::59])+'\n').encode()).hexdigest(), 'subsample')
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
