"""Union compatible pooled screens by intersecting their missing corner masks."""
import argparse
import hashlib
import json
from pathlib import Path


def main(two, other, plan, output):
    a = json.loads(two.read_text())
    b = json.loads(other.read_text())
    p = json.loads(plan.read_text())
    assert a['stage'] == b['stage'] == p['stage']
    assert all(a['source_hashes'][r] == h for r, h in p['source_hashes'].items())
    reports = {r['body']: dict(r) for r in a['reports']}
    for r in b['reports']:
        if r['body'] in reports:
            old = reports[r['body']]
            missing = sorted(set(old['missing_indices']) & set(r['missing_indices']))
            old['missing_indices'] = missing
            old['union_missing'] = len(missing)
            old['sources'] = old['sources'] + r['sources']
        else:
            reports[r['body']] = dict(r)
    ordered = sorted(reports.values(), key=lambda r: (r['union_missing'], r['body']))
    result = dict(stage=a['stage'], source_hashes=a['source_hashes'], reports=ordered,
                  inputs=[hashlib.sha256(f.read_bytes()).hexdigest() for f in (two, other, plan)],
                  scope='Union of recorded offers only. Missing corners remain unknown.')
    output.write_text(json.dumps(result, indent=2) + '\n')
    print('candidates', len(ordered), 'complete', sum(not r['union_missing'] for r in ordered))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('two', 'other', 'plan', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    main(args.two, args.other, args.plan, args.output)
