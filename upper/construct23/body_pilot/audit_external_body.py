"""Compare an imported full body with the named complete and indexed inventories."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(TOP), str(TOP / 'residual23'), str(ROOT / 'lower/h200')]
from finalize import body_actions
from wave_neighbor_cover import bundles


def canonical(raw):
    return body_actions(bytes.fromhex(raw))[0]


def main(bundle, name):
    rec = json.loads((bundle / 'manifest.json').read_text())[name]
    key = canonical(rec['body'])
    inventories = {}
    for folder in bundles(None):
        manifest = folder / 'manifest.json'
        entries = json.loads(manifest.read_text())
        inventories[str(folder.relative_to(ROOT))] = [
            canonical(v['body']) for k, v in entries.items()
            if folder.resolve() != bundle.resolve() or k != name
        ]
    local = json.loads((TOP / 'residual23/local-bundle-manifest.json').read_text())
    inventories['local-bundle-manifest'] = [canonical(v['body']) for v in local.values()]
    for name_in in ('global-return-completed.tsv', 'family-wave/seams-additional.txt',
                    'global-return-gaps.tsv'):
        file = ROOT / 'lower/h200/results' / name_in
        inventories[name_in] = [canonical(line.split()[0]) for line in file.read_text().splitlines()]
    union = set().union(*(set(items) for items in inventories.values()))
    matches = [label for label, items in inventories.items() if key in items]
    report = dict(body=rec['body'], canonical_sha256=hashlib.sha256(key).hexdigest(),
                  distinct_other_named_body_orbits=len(union), matches=matches,
                  inventory_counts={k: len(v) for k, v in inventories.items()},
                  scope='Named complete, seam and frozen indexed body inventories. Historical partial coverage is not reconciled.')
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle', type=Path)
    parser.add_argument('name')
    args = parser.parse_args()
    main(args.bundle.resolve(), args.name)
