"""Summarize the three compiled-rule experiments and replay example rules."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from entry_pair_certificate import entry
from extend23 import check
from global_checker_interleaved_fiber import inv, mul
from global_checker_route import B, End
from model import identity, play, undo


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('all', 'unconditional', 'conditional'):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    reports = {name: json.loads(getattr(args, name).read_text())
               for name in ('all', 'unconditional', 'conditional')}
    assert len({r['manifest_sha256'] for r in reports.values()}) == 1
    assert len({r['receipts_sha256'] for r in reports.values()}) == 1
    assert all(not r['shortlex'] for r in reports.values())
    assert all(r['compiled'] and r['rule_kind'] == name for name, r in reports.items())
    rows = [reports[name]['rows'] for name in reports]
    assert len({len(r) for r in rows}) == 1
    for a, u, c in zip(*rows):
        assert (a['receipt_line'], a['slice'], a['trit']) == (u['receipt_line'], u['slice'], u['trit']) == (c['receipt_line'], c['slice'], c['trit'])
        assert a['new'] >= max(u['new'], c['new'])
    end = End(B)
    source = HERE.parent/'results/family-wave/mixed-aligned/receipts.tsv'
    lines = source.read_text().splitlines()
    examples = reports['all']['rule_examples']
    for row in examples:
        t, v, u, w, _ = lines[row['receipt_line']-1].split()
        anchor = bytes.fromhex(row['anchor'])
        matches = [entry(int(a), int(b), physical=False) for a, b in ((t, v), (u, w))]
        original = next(sol for x, sol in matches if x == anchor)
        forward = list(undo(original))
        segment, tail, replacement = row['segment'], row['tail'], row['replacement']
        assert forward[-len(segment+tail):] == segment+tail
        h = mul(inv(play(identity, segment+tail)), play(identity, replacement+tail))
        c, t = divmod(row['b_rank'], 81)
        b = mul(end.core[c], end.trit[t])
        assert h[:36] == b[:36]
        pairs = sorted({tuple(sorted((h[i], b[i]))) for i in range(36, 60) if h[i] != b[i]})
        assert pairs == list(map(tuple, row['center_equalities']))
        assert all(anchor[i] == anchor[j] for i, j in pairs)
        assert mul(anchor, h) == mul(anchor, b)
        changed = forward[:-len(segment+tail)] + replacement + tail
        candidate = mul(anchor, b)
        check(candidate, undo(changed), len(original))
    summary = dict(receipts_sha256=reports['all']['receipts_sha256'],
        manifest_sha256=reports['all']['manifest_sha256'],
        totals={k: dict(r['totals'], holes=r['holes']) for k, r in reports.items()},
        conditional_extra_over_unconditional=reports['all']['totals']['new']-reports['unconditional']['totals']['new'],
        compiled_rules=reports['all']['compiled_rules'],
        equality_patterns=reports['all']['equality_patterns'],
        applications=reports['all']['applications'], dual_replayed_examples=examples,
        scope='Fixed archived intersections, no shortlex or historical deduplication. '
              'Rule counts are per distinct segment/tail/replacement, not distinct solved states.')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
