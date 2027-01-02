"""Costed upper bounds for interleaved heads with a cheap final run."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json
import subprocess
import tempfile

from global_checker_cells import HIST
from global_checker_run_frontier import profile, A, B, POP

ROOT = Path(__file__).resolve().parent


def main():
    start = monotonic()
    profiles = [profile(A, B)[0], profile(B, A)[0]]
    data = '9\n'
    for p in profiles:
        data += str(len(p)) + '\n'
        data += ''.join(' '.join(map(str, (*key, n))) + '\n' for key, n in sorted(p.items()))
    with tempfile.TemporaryDirectory(prefix='fto-cheap-tail-') as td:
        exe = str(Path(td) / 'count')
        subprocess.run(['c++', '-O3', '-std=c++17', str(ROOT / 'global_checker_cheap_tail.cpp'),
                        '-o', exe], check=True, timeout=30)
        out = subprocess.run([exe], input=data, text=True, capture_output=True,
                             check=True, timeout=60).stdout
    counts, long = {}, {}
    for s, k, b, c, n, m in (line.split() for line in out.splitlines()):
        key = tuple(map(int, (s, k, b, c)))
        counts[key], long[key] = int(n), int(m)
    # Check the unpruned two-run case and the three-run case when the
    # tail cap is one. Other three-run caps can slide into the tail.
    for s in (0, 1):
        h = Counter()
        for (d, _, _), n in profiles[s].items():
            h[d] += n
        assert [h[d] for d in range(1, 12)] == HIST[1:]
    for k in (2, 3):
        head = [1] + [0] * 23
        for _ in range(k - 1):
            head = [sum(head[t-d] * HIST[d] for d in range(1, min(t, 11)+1))
                    for t in range(24)]
        for b in (21, 23):
            for c in range(1, 5):
                expected = sum(head[t] * sum(HIST[1:min(c, b-t)+1]) for t in range(b+1))
                assert all(counts[s, k, b, c] <= expected for s in (0, 1))
                if k == 2 or c == 1:
                    assert all(counts[s, k, b, c] == expected for s in (0, 1))
    prior = json.loads((ROOT / 'results/global-checker-run-frontier.json').read_text())
    base = {r['budget']: r['upper'] for r in prior['rows'] if r['runs'] == 5}
    rows = []
    for b in (21, 23):
        for c in range(1, 5):
            extra = 0
            for k in range(6, 10):
                extra += 12 * sum(counts[s, k, b, c] for s in (0, 1))
                upper = base[b] + extra
                rows.append(dict(budget=b, tail_cap=c, max_runs=k, extra_tuple_upper=extra,
                                 union_upper=upper, fraction_upper=min(1, upper / POP),
                                 missing_lower=max(0, POP-upper)))
    long_rows = []
    for b in (21, 23):
        for c in range(1, 5):
            n = 0
            for k in range(2, 10):
                n += 12 * sum(long[s, k, b, c] for s in (0, 1))
                long_rows.append(dict(budget=b, tail_cap=c, max_runs=k,
                    incremental_tuple_upper=n, fraction_of_fixed_population=n/POP))
    result = dict(population_fixed_frame=POP, rows=rows, long_head_rows=long_rows,
                  seconds=round(monotonic()-start, 3),
                  scope='Union of unrestricted <=5-run routes and <=K-run routes '
                        'whose final run costs <=C. Counts normalized labelled tuples '
                        'with multiplicity, across both boards and 12 frames. Native '
                        'subgroup prices and population are computational premises.')
    (ROOT / 'results/global-checker-cheap-tail.json').write_text(json.dumps(result, indent=2)+'\n')
    for r in rows:
        if r['max_runs'] in (7, 8, 9) and r['fraction_upper'] < 1:
            print(r['budget'], r['tail_cap'], r['max_runs'], round(100*r['fraction_upper'], 6))
    print('seconds', result['seconds'])


if __name__ == '__main__':
    main()
