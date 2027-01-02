"""Recompute the paper's recorded bounds for a named frozen audit."""
import argparse
import json
import re

import paper_stats


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('snapshot', help='UTC snapshot name, YYYYMMDD-HHMM')
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    if not re.fullmatch(r'\d{8}-\d{4}', args.snapshot):
        ap.error('invalid snapshot name')
    paper_stats.SNAPSHOT = paper_stats.ROOT / 'audits' / args.snapshot
    data = paper_stats.stats()
    data['recorded_solution_bound'] = data.pop('maximum_supplied_length')
    result = json.dumps(data, indent=2) + '\n'
    if args.check:
        if (paper_stats.SNAPSHOT / 'paper-stats.json').read_text() != result:
            raise ValueError('paper statistics mismatch')
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
