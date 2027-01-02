"""Verify the saved two-turn experiment or rebuild it from free-palette factors."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import subprocess

from family_wave_slice import (BUCKETS, TOKENS, SIZE, FREE, HERE, digest, build,
                               fields, projection, capacity, transform_body)
from model import frames, play, require, moves, rotations


SAVED = HERE / 'results/family-wave/fan'
EXT = [(0,9),(0,2),(0,10),(0,5),(0,13),(8,9),(8,2),(1,2)]


def audit():
    seen = set()
    for tok in TOKENS:
        n = tok >> 60
        r = (tok & ((1 << 60)-1)) >> (4*n)
        x = play(frames[r], [(tok >> (4*i)) & 15 for i in reversed(range(n))])
        for pair in EXT:
            for t in product(range(3), repeat=4):
                tail = [f for i,f in zip(t,[3,4,6,7]) for _ in range(i)]
                y = play(x, list(pair)+tail)
                require(play(x, list(reversed(pair))+tail)[24:36] == y[24:36], 'order')
                images = {transform_body(y[24:],g)[:12] for g in range(576)}
                require(len(images)==576 and min(images) not in seen, 'symmetry')
                seen.add(min(images))
    return len(seen)


def limits(path):
    lo, hi, raw, line = path.read_text().splitlines()
    require(lo==hi and fields(lo)['max'] >= fields(lo)['min'], 'edge counts')
    def read(row):
        a = row.split()
        return {k:v if k=='edge' else int(v) for k,v in zip(a[::2],a[1::2])}
    r, q = read(raw), read(line)
    n = 369600**2
    require(r['under']==r['uncovered']==0 and r['min_pair']>=n, 'raw')
    require(q['least_whole']==q['charge_a']//4+q['charge_b']//4, 'local charge')
    require(q['total_ceiling'] <= capacity()['complete_through15']*81, 'global charge')
    return dict(raw=r, charged=q, per_edge=n, all_edges=n*19958400)


def summary(d):
    stats = Counter()
    batch = direct = 0.
    for idx,k in enumerate(BUCKETS):
        lines = (d/f'batch{k}').read_text().splitlines()
        ref = (d/f'direct{k}').read_text().splitlines()
        require(len(lines)==11 and len(ref)==16, 'panels')
        batch += float(lines[-1].split()[-1])
        distinct = int(lines[1].split()[1])
        require(distinct==[12855170,17135684][idx], 'distinct')
        for m,row in enumerate(lines[2:-1]):
            a,b = fields(row),fields(ref[2*m])
            require(a.pop('masks')>0 and b.pop('masks')==0 and a==b, 'direct comparison')
            direct += float(ref[2*m+1].split()[-1])
            require(a.pop('lane')==m and a['starts']==2*distinct, 'input')
            require(a['combined']==sum(a[f'closed{i}'] for i in (1,2,3)), 'joint')
            require(a['checked']==sum(a[f'first{i}'] for i in (1,2,3)), 'checks')
            require(a['short']+a['combined']==a['left']+a['right']-a['both']+a['shared'], 'orders')
            require(a['blocks']==a['short']+a['checked']+sum(a[f'single{i}'] for i in (1,2,3)), 'blocks')
            stats.update(a)
    full = stats['combined']+stats['short']
    lo = hi = SIZE*stats['blocks']
    for i,miss in enumerate((32,2489,168765),1):
        pending = stats[f'first{i}']-stats[f'closed{i}']
        singles = stats[f'single{i}']
        lo -= miss*(singles+pending)
        hi -= miss*singles+pending
    require(full*SIZE < lo <= hi < SIZE*stats['blocks'], 'coverage')
    return dict(edge_orbits=audit(), counts=dict(stats), full=full, full_orbits=full*SIZE,
                min_orbits=lo, max_orbits=hi, limits=limits(d/'limits'),
                timing=dict(batch=round(batch,6),direct=round(direct,6),speedup=round(direct/batch,3)))


def rebuild(d, factors):
    build(d)
    (d/'physical').write_bytes(projection())
    for name in ('fan','fan_control','prefix'):
        subprocess.run(['c++','-O3','-std=c++17','-pthread','-march=native',
                        HERE/f'family_wave_{name}.cpp','-o',d/name],check=True)
    data = bytes(v-24 for p in moves+rotations for v in p[24:36])
    with (d/'limits').open('x') as out:
        subprocess.run([d/'prefix'], input=data, stdout=out, check=True)
    hashes = json.loads((FREE/'result.json').read_text())['factors']
    for i,k in enumerate(BUCKETS):
        file = factors/f'g{k}.right'
        require(digest(file)==hashes[file.name], 'path list')
        with file.open('rb') as stream:
            require(int.from_bytes(stream.read(8),'little')==TOKENS[i], 'edge input')
        args = [d/'model',d/'physical',file,'2']
        with (d/f'batch{k}').open('x') as out:
            subprocess.run([d/'fan',*args],stdout=out,check=True)
        with (d/f'direct{k}').open('x') as out:
            for m in range(8):
                subprocess.run([d/'fan_control',*args,str(m)],stdout=out,check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,help='new output directory')
    parser.add_argument('--factors',type=Path,help='path lists from family_wave_free.py')
    args = parser.parse_args()
    saved = summary(SAVED)
    require(saved==json.loads((SAVED/'result.json').read_text()), 'saved totals')
    if args.run:
        require(args.factors is not None, 'provide --factors')
        rebuild(args.run.resolve(),args.factors)
        new = summary(args.run)
        print('Fresh timings',new.pop('timing'))
        saved.pop('timing')
        require(new==saved,'native counts')
    print('Complete blocks',saved['full'],'position orbits',saved['min_orbits'],'to',saved['max_orbits'])


if __name__ == '__main__':
    main()
