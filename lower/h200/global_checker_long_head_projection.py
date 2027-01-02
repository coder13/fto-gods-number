"""Count long-head routes at fixed run counts on each named slice.

The center projection forgets color names and therefore overcounts the
named slice. Symmetry divides the orbit count exactly for each partition.
"""
from collections import Counter
from pathlib import Path
from time import monotonic
import json
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT
from global_checker_guard_slice_seeds import S, transform
from global_checker_interleaved_projection import quotient, norm
from global_checker_route import A, B, End
from global_checker_segment_supply import prepare
from model import frames, group_actions


def main():
    start = monotonic()
    _, index, _, _, _ = quotient(0)
    sizes = Counter(index.values())
    plan = json.loads((ROOT / 'results/global-checker-guard-selected-slices.json').read_text())
    palettes = [bytes.fromhex(o['representative']) for r in plan['rows']
                for o in r['color_orbits']]
    group = [(p,c) for p,c in group_actions() if {p[i] for i in S[0]} == set(S[0])]
    assert len(group) == 288
    assert all(transform(f,p,c) in frames for p,c in group for f in frames)
    colour_orbits = []
    for palette in palettes:
        d = dict(zip(S[0], palette))
        images = {bytes(c[d[p[i]]] for i in S[0]) for p,c in group}
        assert all(index[norm(x)] == index[norm(palette)] for x in images)
        colour_orbits.append(len(images))
    ids = [index[norm(x)] for x in palettes]
    unique = sorted(set(ids))
    data, _ = prepare(0, [End(A), End(B)])
    data += str(len(unique)) + '\n' + ' '.join(map(str, unique)) + '\n17 21 23 7\n'
    with tempfile.TemporaryDirectory(prefix='fto-long-head-projection-') as td:
        exe = str(Path(td) / 'count')
        subprocess.run(['c++', '-O3', '-std=c++17',
                        str(ROOT / 'global_checker_long_head_projection.cpp'), '-o', exe],
                       check=True, timeout=30)
        raw = subprocess.run([exe], input=data, text=True, capture_output=True,
                             check=True, timeout=45).stdout
    counts = {(int(first), int(k), int(j), int(b), int(c)): int(n)
              for first, k, j, b, c, n in (line.split() for line in raw.splitlines())}
    old = json.loads((ROOT / 'results/global-checker-long-head-slice-bound.json').read_text())
    old = {(r['slice'], r['budget'], r['tail_cap'], r['max_runs']): r['upper'] for r in old['rows']}
    rows = []
    for rid, orbit in enumerate(ids):
        j = unique.index(orbit)
        for b in (21, 23):
            for cap in (1, 2):
                total = 0
                for k in range(2, 9):
                    n = sum(counts[first, k, j, b, cap] for first in (0, 1))
                    assert n % sizes[orbit] == 0
                    # Across all goal frames the paired group acts transitively
                    # on the named palette orbit. Its members have equal tuple
                    # counts. The unlabelled partition count includes this
                    # orbit and possibly other named-color orbits.
                    total += (12 * n) // colour_orbits[rid]
                    rows.append(dict(slice=rid, budget=b, tail_cap=cap, max_runs=k,
                                     partition_tuple_upper=total,
                                     upper=min(total, old[rid, b, cap, k])))
    lookup = {(r['slice'], r['budget'], r['tail_cap'], r['max_runs']):
              r['partition_tuple_upper'] for r in rows}
    hybrid = []
    for rid in range(len(palettes)):
        for b in (21, 23):
            # Disjoint run-count buckets: <=6 with tail <=2, plus exactly
            # 7 with tail <=1. Subtract only the identical raw count buckets.
            bound = lookup[rid,b,2,6] + lookup[rid,b,1,7] - lookup[rid,b,1,6]
            hybrid.append(dict(slice=rid, budget=b, upper=bound))
    result = dict(slice_population=old_population(), rows=rows, hybrid=hybrid,
                  named_orbit_sizes=colour_orbits, seconds=round(monotonic()-start, 3), scope='Upper bounds for head '
                  'price >=17 and last run price <=C, all frames and orders. '
                  'Counts unlabelled center-partition matches. Across all 12 frames '
                  'each named palette in its paired-action orbit receives the same '
                  'tuple count, so division by the named orbit size is conservative. '
                  'Counts may repeat full states.')
    (ROOT / 'results/global-checker-long-head-projection.json').write_text(json.dumps(result, indent=2)+'\n')
    for b in (21, 23):
        for c in (1, 2):
            for k in (4, 5, 6, 7, 8):
                values = [r['upper'] for r in rows if (r['budget'], r['tail_cap'], r['max_runs']) == (b,c,k)]
                print(b,c,k,round(100*min(values)/result['slice_population'], 6),
                      round(100*max(values)/result['slice_population'], 6))
        values = [r['upper'] for r in hybrid if r['budget']==b]
        print(b, 'hybrid', round(100*min(values)/result['slice_population'], 6),
              round(100*max(values)/result['slice_population'], 6))
    print('seconds', result['seconds'])


def old_population():
    return json.loads((ROOT / 'results/global-checker-long-head-slice-bound.json').read_text())['slice_population']


if __name__ == '__main__':
    main()
