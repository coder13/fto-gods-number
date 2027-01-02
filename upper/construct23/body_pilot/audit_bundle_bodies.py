"""Compare a bundle against named body inventories in one canonicalization pass."""
import argparse
from collections import defaultdict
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


def main(bundle):
    records = json.loads((bundle / 'manifest.json').read_text())
    keys = {body_actions(bytes.fromhex(v['body']))[0]: k for k, v in records.items()}
    assert len(keys) == len(records)
    matches = {k: [] for k in records}
    counts = {}

    def compare(label, items):
        counts[label] = len(items)
        for name, body in items:
            target = keys.get(body_actions(bytes.fromhex(body))[0])
            if target is not None:
                matches[target].append([label, name])

    for folder in bundles(None):
        if folder.resolve() == bundle.resolve():
            continue
        file = folder / 'manifest.json'
        entries = json.loads(file.read_text())
        compare(str(folder.relative_to(ROOT)), [(k, v['body']) for k, v in entries.items()])
    local = json.loads((TOP / 'residual23/local-bundle-manifest.json').read_text())
    compare('local-bundle-manifest', [(k, v['body']) for k, v in local.items()])
    for name in ('global-return-completed.tsv', 'family-wave/seams-additional.txt', 'global-return-gaps.tsv'):
        lines = (ROOT / 'lower/h200/results' / name).read_text().splitlines()
        compare(name, [(i, line.split()[0]) for i, line in enumerate(lines)])
    return dict(matches=matches, inventory_counts=counts,
                manifest_sha256=hashlib.sha256((bundle / 'manifest.json').read_bytes()).hexdigest(),
                scope='Named body inventories only. Historical partial coverage is unreconciled.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle', type=Path)
    args = parser.parse_args()
    print(json.dumps(main(args.bundle.resolve()), indent=2, sort_keys=True))
