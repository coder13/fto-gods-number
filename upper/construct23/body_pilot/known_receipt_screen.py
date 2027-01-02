"""Subtract indexed and repair witnesses from a pooled candidate screen."""
import argparse
import json
from pathlib import Path
import sys
from collections import Counter, defaultdict

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(TOP), str(TOP / 'residual23'), str(ROOT / 'lower/h200')]
from finalize import body_actions, canonical
from model import corner_tree


def main(screen, out, before):
    data = json.loads(screen.read_text())
    rows = [line.split() for line in (ROOT / 'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    keys = {bytes.fromhex(r['body']) for r in data['reports']}
    known = defaultdict(set)
    corners = sorted(corner_tree())
    files = [TOP / 'wave_direct.tsv', TOP / 'wave_gaps.tsv', TOP / 'extend_gaps.tsv']
    for path in TOP.glob('*_hits.tsv'):
        stem = path.name.removeprefix('round').removesuffix('_hits.tsv')
        if not stem.isdigit() or int(stem) < before:
            files.append(path)
    for file in files:
        for line in file.read_text().splitlines():
            row, corner, _ = line.split()
            body = bytes.fromhex(rows[int(row)][0])
            key = body_actions(body)[0]
            if key in keys:
                known[key].add(canonical(corners[int(corner)] + body))
    for line in (TOP / 'repair_words.tsv').read_text().splitlines():
        state = bytes.fromhex(line.split()[0])
        key = body_actions(state[24:])[0]
        if key in keys:
            known[key].add(canonical(state))
    reports = []
    for i, report in enumerate(data['reports']):
        body = bytes.fromhex(report['body'])
        remaining = [j for j in report['missing_indices'] if canonical(corners[j] + body) not in known[body]]
        reports.append(dict(candidate=i, pooled_missing=report['union_missing'],
                            remaining_after_known=len(remaining), indices=remaining))
    out.write_text(json.dumps(reports, indent=2) + '\n')
    print('remaining histogram', dict(sorted(Counter(r['remaining_after_known'] for r in reports).items())))
    print('closed by known receipts', [r['candidate'] for r in reports if not r['remaining_after_known']])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('screen', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--before-round', type=int, required=True)
    args = parser.parse_args()
    main(args.screen, args.output, args.before_round)
