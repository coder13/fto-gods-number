"""Estimate the makespan of the six fixed queues, without changing workers.

Times are conditional on positive completion. A hard unresolved family can
take arbitrarily longer. The estimate excludes transfer and downtime.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from priority_groups import GROUPS, pending
from target_eta import classify, durations


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('snapshots', type=Path, nargs=6)
    p.add_argument('--fallback-seconds', type=float, default=265)
    p.add_argument('--prior-count', type=int, default=10)
    a = p.parse_args()
    if a.fallback_seconds <= 0 or a.prior_count < 1:
        p.error('positive fallback and prior count required')
    plan = json.loads(a.plan.read_text())
    queues = plan['live_prefixes'] + plan['new_queues']
    if len(queues) != 6 or len(set(sum(queues, []))) != sum(map(len, queues)):
        p.error('expected six disjoint queues')
    groups = classify()
    done, _ = pending()
    samples = {}
    for snap in a.snapshots:
        for line in (snap/'audit.log').read_text().splitlines():
            if m := re.match(r'audited (\d+) verified 11520', line):
                done.add(int(m[1]))
        for i, seconds in durations(snap/'search.log').items():
            if i in groups and seconds > 0:
                samples.setdefault(i, seconds)
    by_group = defaultdict(list)
    for i, seconds in samples.items():
        by_group[groups[i]].append(seconds)
    rates = {g: (sum(by_group[g]) + a.prior_count*a.fallback_seconds) /
             (len(by_group[g]) + a.prior_count) for g in GROUPS}
    estimates = []
    for j, queue in enumerate(queues, 1):
        left = [i for i in queue if i not in done]
        seconds = sum(rates[groups[i]] for i in left)
        estimates.append(seconds)
        print(f'worker {j}: {len(left)}/{len(queue)} left, '
              f'{seconds/3600:.1f} conditional hours')
    print(f'fixed-queue makespan {max(estimates)/3600:.1f} hours; '
          f'ideal balance {sum(estimates)/21600:.1f} hours')
    print('Unmeasured groups:', ', '.join(g for g in GROUPS if not by_group[g]) or 'none')
    print('Excludes transfer, downtime and unresolved hard cases.')


if __name__ == '__main__':
    main()
