"""Replay fixed-edge checkerboard coverage and check the resource estimates."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import subprocess

from family_wave_free import BUCKETS, HERE, SAVED as FREE, build, digest, projection
from model import frames, play, require
from neighbor_seeds import transform_body


def edge_orbits(token):
    n=token>>60
    r=(token&((1<<60)-1))>>(4*n)
    x=play(frames[r],[(token>>(4*i))&15 for i in reversed(range(n))]+[0])
    touched=Counter()
    for t in product(range(3),repeat=4):
        y=play(x,[f for i,f in zip(t,[3,4,6,7]) for _ in range(i)])
        images={transform_body(y[24:],g)[:12] for g in range(576)}
        touched[min(images),len(images)]+=1
    return touched

SAVED = HERE / 'results/family-wave/slice'
TOKENS = [13838254840080788057, 9223372042282671269]
SIZE = 933120
BLOCKS = 33659265024000000
UNIVERSE = 31408133379194880000000
ORBITS = 654336112126691174304


def capacity():
    # Either final class. Strip final moves belonging to that class.
    count = [1, 8, 96]
    while len(count) <= 15:
        count.append(12*(count[-1]+count[-2]))
    a, b, c, d = (sum(count[:k+1]) for k in range(12, 16))
    require((a,b,c,d) == (13641450767049,176359447872201,2280010783670985,
                          29476442778518217), 'normal counts')
    require(SIZE*BLOCKS == UNIVERSE, 'blocks')
    return dict(any_through14=2*c, complete_through14=2*((c+a+b+c)//4),
                complete_through15=2*((d+a+b+c)//4), blocks_one_side=BLOCKS)


def fields(line):
    tokens = line.split()
    require(len(tokens)%2 == 0, 'line')
    return {k:float(v) if k.endswith('_s') or k in ('init','first','check','group')
            else int(v) for k,v in zip(tokens[::2],tokens[1::2])}


def read(path, order):
    lines = path.read_text().splitlines()
    require(len(lines) == 10 and lines[2] == 'products 109125 table 109125 disjoint 660 '
            'table 904 disjoint 10864 table 904 disjoint 10864 table 32 disjoint 11519', 'tables')
    a, times, indexed, general, tests, diff = [fields(lines[i]) for i in (0,1,3,4,5,6)]
    require(general['general_products'] == 2489**2, 'general')
    counts = [fields(row) for row in lines[7:]]
    require(a['starts'] == [12855170,17135684][order], 'endpoint count')
    require(a['paths'] == [15433778,21878151][order], 'input size')
    require(a['multiple'] == sum(c['blocks'] for c in counts), 'batches')
    for j,c in enumerate(counts):
        require(c['class'] == j and c['pair'] <= c['closed'] <= c['blocks'], 'class order')
        require(c['added']+c['misses'] == (32 if j else 2489)*c['blocks'], 'credit')
    require(counts[2]['closed'] == counts[2]['blocks'], 'two radius ten')
    closed = a['short'] + sum(c['closed'] for c in counts)
    all_blocks = a['short']+a['single10']+a['single9']+a['multiple']
    missing = a['single10']*32+a['single9']*2489+sum(c['misses'] for c in counts)
    simd, scalar = ('first','check') if order == 0 else ('check','first')
    base = times['init']+times['group']+indexed['rank_s']
    fast = base+times[simd]+indexed['compile_s']+indexed['indexed_s']
    old = base+times[scalar]+general['general_s']+indexed['indexed_s']
    return dict(source=a, classes=counts, differences=diff['deltas'],
                indexed_queries=tests['indexed_probes'], direct_queries=tests['scalar_probes'],
                complete=closed, total=all_blocks, missing=missing, covered=SIZE*all_blocks-missing,
                chosen_seconds=round(fast,8), estimated_general_seconds=round(old,8))


def summary(directory):
    old = set()
    rows = []
    for i,k in enumerate(BUCKETS):
        edges = edge_orbits(TOKENS[i])
        require(len(edges)==81 and all(s==576 and m==1 for (_,s),m in edges.items()), 'edge stabilizer')
        require(old.isdisjoint(edges), 'edge overlap')
        old.update(edges)
        rows.append(read(directory/f'audit{i}', i))
    hits = sum(x['complete'] for x in rows)
    elapsed = sum(x['chosen_seconds'] for x in rows)
    # 0.60 USD per GPU-hour is a historical planning assumption.
    seconds = 1_000_000 * 100 * 3600 // 60
    return dict(capacity=capacity(), groups=rows, distinct_edge_orbits=len(old),
                complete=hits, complete_position_orbits=hits*SIZE,
                all_position_orbits=sum(x['covered'] for x in rows),
                blocks_per_second=round(hits/elapsed,3),
                million_required_per_second=round(ORBITS/SIZE/seconds,3),
                month_required_per_second=round(ORBITS/SIZE/(720*3600),3))


def stable(obj):
    return [{k:v for k,v in row.items() if not k.endswith('seconds')} for row in obj['groups']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,help='new output directory for both controls')
    parser.add_argument('--factors',type=Path,help='path lists from family_wave_free.py')
    args = parser.parse_args()
    old = summary(SAVED)
    require(old == json.loads((SAVED/'result.json').read_text()), 'saved totals')
    if args.run:
        require(args.factors is not None,'provide --factors')
        d = args.run.resolve()
        build(d)
        (d/'physical').write_bytes(projection())
        subprocess.run(['c++','-O3','-std=c++17','-pthread','-march=native',
                        HERE/'family_wave_slice.cpp','-o',d/'test'],check=True)
        factors = json.loads((FREE/'result.json').read_text())['factors']
        for i,k in enumerate(BUCKETS):
            file = args.factors/f'g{k}.right'
            require(digest(file)==factors[file.name], 'path list')
            with file.open('rb') as stream:
                require(int.from_bytes(stream.read(8),'little') == TOKENS[i], 'edge input')
            with (d/f'audit{i}').open('x') as out:
                subprocess.run([d/'test',d/'model',d/'physical',file,'2','0',str(i+1)],
                               stdout=out,check=True)
        require(stable(summary(d)) == stable(old), 'native counts')
    print('Complete blocks',old['complete'],'position orbits',old['complete_position_orbits'])


if __name__ == '__main__':
    main()
