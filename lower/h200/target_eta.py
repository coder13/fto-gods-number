"""Estimate selected-family search time from completed search log intervals.

Unfinished families are censored. Estimates assume future families finish
at the observed rate and cannot predict time to an elusive negative case.
"""
import argparse
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import re
from statistics import mean, median

from priority_groups import GROUPS, RESULTS, group, pending


def classify():
    with gzip.open(RESULTS / 'pilot24/catalogue.gz', 'rt') as f:
        orders = {i: int(s.split()[1]) for i, s in enumerate(f, 31)}
    with (RESULTS / 'pilot24/queue.tsv').open() as f:
        return {int(r['family']): group(r, orders[int(r['family'])])
                for r in csv.DictReader(f, delimiter='\t')}


def durations(path):
    current = None
    results = {}
    for line in path.read_text().splitlines():
        m = re.match(r'start (\d+) 23 \d+ elapsed ([\d.]+)', line)
        if m:
            if current and current[2]:
                i, start, _ = current
                results[i] = float(m[2]) - start
            current = [int(m[1]), float(m[2]), False]
        elif current and line.startswith(f'supplied {current[0]} 23 '):
            current[2] = True
    # The last family's next start time is unavailable.
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('logs', nargs='+', type=Path)
    ap.add_argument('--fallback-seconds', type=float, default=265,
                    help='planning assumption for unobserved groups')
    ap.add_argument('--prior-count', type=int, default=10,
                    help='weight of the planning assumption in small groups')
    ap.add_argument('--workers', type=int, default=1,
                    help='number of continuously utilized equal-speed workers')
    a = ap.parse_args()
    if a.fallback_seconds <= 0 or a.prior_count < 1 or a.workers < 1:
        ap.error('positive fallback, prior count and worker count required')
    groups = classify()
    _, remaining = pending()
    samples = {}
    for path in a.logs:
        for i, seconds in durations(path).items():
            if i in groups and seconds > 0:
                samples.setdefault(i, seconds)
    by_group = defaultdict(list)
    for i, seconds in samples.items():
        by_group[groups[i]].append(seconds)
    if not samples:
        ap.error('no complete timed families')
    fallback = a.fallback_seconds
    total = 0
    for g in GROUPS:
        n = sum(row[1] == g for row in remaining)
        observed = by_group[g]
        rate = (sum(observed) + a.prior_count * fallback) / (len(observed) + a.prior_count)
        total += n * rate
        print(g, 'remaining', n, 'timed', len(observed),
              'planning seconds', round(rate, 1),
              'median', round(median(observed), 1) if observed else 'fallback')
    print('conditional remaining hours', round(total / 3600, 1),
          'fallback seconds', fallback, 'prior count', a.prior_count,
          'pooled observed seconds', round(mean(samples.values()), 1))
    print('ideal elapsed hours at', a.workers, 'workers',
          round(total / 3600 / a.workers, 1),
          '(excludes setup, imbalance and downtime)')


if __name__ == '__main__':
    main()
