"""Recompute the numerical tables in the frozen verification paper."""
import argparse
from collections import Counter
import json
from pathlib import Path

from priority_groups import GROUPS
from target_eta import classify

ROOT = Path(__file__).resolve().parent / 'results'
SNAPSHOT = ROOT / 'audits/20261231-0755'


def stats():
    pilot = [x.split() for x in
             (ROOT / 'pilot24/index-at-handoff.tsv').read_text().splitlines()[1:]]
    extra = [x.split() for x in (SNAPSHOT / 'completed.tsv').read_text().splitlines()[1:]]
    groups = classify()
    ids = [int(x[0]) for x in pilot + extra]
    if len(set(ids)) != len(ids) or set(int(x[0]) for x in pilot) & set(groups):
        raise ValueError('overlapping family identifiers')
    maxima = Counter(int(x[4]) for x in pilot)
    maxima.update(int(x[1]) for x in extra)
    queued = Counter(groups.values())
    audited = Counter(groups[int(x[0])] for x in extra)
    return {'pilot': len(pilot), 'additional': len(extra), 'families': len(ids),
            'family_rows': len(ids)*11520,
            'maximum_supplied_length': dict(sorted(maxima.items())),
            'groups': {g: {'queued': queued[g], 'audited': audited[g]} for g in GROUPS}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    result = json.dumps(stats(), indent=2) + '\n'
    path = SNAPSHOT / 'paper-stats.json'
    if a.check:
        if path.read_text() != result:
            raise ValueError('paper statistics mismatch')
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
