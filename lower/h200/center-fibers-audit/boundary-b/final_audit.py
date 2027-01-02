"""Recheck the completed B receipts and all separately recorded witnesses."""
from pathlib import Path
import json
import sys

import audit_v2
import shared_v2 as shared
from single_target import check_solution


def main(root):
    result = audit_v2.audit(root)
    seeded = json.loads((root / 'result-seeded.json').read_text())
    seed_plan = json.loads((root / 'seed-plan.json').read_text())
    events = [json.loads(s) for s in (root / 'journal.jsonl').read_text().splitlines()]
    if len(events) % 2:
        raise ValueError('unfinished attempt')
    for start, end in zip(events[::2], events[1::2]):
        if start['event'] != 'start' or end['event'] != 'end' or start['attempt'] != end['attempt']:
            raise ValueError('journal order')
    spent = round(sum(e['wall_seconds'] for e in events if e['event'] == 'end'), 3)
    if spent > json.loads((root / 'plan.json').read_text())['cap_seconds']:
        raise ValueError('cap exceeded')
    for group, names in shared.GROUPS.items():
        for name in names:
            row = result['targets'][group][name]
            if name in seed_plan['seeds']:
                seed = seed_plan['seeds'][name]
                path = shared.HERE / ('live-witness-' + name + '.json')
                if shared.digest(path) != seed['sha256'] or row['status'] == 'conditional_exclusion':
                    raise ValueError('seed mismatch')
                row.update(status='witness', witness=seed['witness'], seed_sha256=seed['sha256'])
            if row['status'] == 'witness':
                w = row['witness']
                checked = check_solution(shared.HERE / 'cases' / (name + '.tsv'),
                                         [int(c, 16) for c in w['solution']], 21)
                if checked != w:
                    raise ValueError('witness replay mismatch')
            if row != seeded['targets'][group][name]:
                raise ValueError('final result mismatch')
    if result != seeded:
        raise ValueError('result metadata mismatch')
    return dict(shards=result['shards'], journal_seconds=spent,
                result_sha256=shared.digest(root / 'result-seeded.json'),
                targets={n: r['status'] for rows in result['targets'].values() for n, r in rows.items()},
                scope='Receipts and witness replays checked. Exclusion depends on native search completeness and the project move model.')


if __name__ == '__main__':
    print(json.dumps(main(Path(sys.argv[1]).resolve()), indent=2))
