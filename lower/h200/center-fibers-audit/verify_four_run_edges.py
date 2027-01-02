"""Independently count four-run edge factorizations in the fixed panel."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from global_checker_interleaved_fiber import inv, mul, proj
from global_checker_route import A, B, End
from model import identity, rotations, step


def main():
    manifest_path = HERE/'four-run-body-panel-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    report = json.loads((HERE/'four-run-body-panel.json').read_text())
    assert sha256(manifest_path.read_bytes()).hexdigest() == report['manifest_sha256']
    ed = tuple(range(24, 36))
    a, b = End(A), End(B)
    assert all(proj(p, ed) == bytes(range(12)) for p in a.core+b.core)
    trits = [[proj(p, ed) for p in group.trit] for group in (a, b)]
    pairs = []
    for left, right in ((trits[0], trits[1]), (trits[1], trits[0])):
        # Meet on the two rightmost factors, instead of the solver's
        # right-to-left lookup of the two leftmost factors.
        pairs.append([(inv(mul(p,q)), 1) for p in left for q in right])
    rows = []
    for row, expected in zip(manifest['bodies'], report['rows'], strict=True):
        assert (row['slice'], row['sample']) == (expected['slice'], expected['sample'])
        body = bytes.fromhex(row['body'])
        counts = []
        for order in range(2):
            suffixes = Counter(mul(p,q) for p in trits[order] for q in trits[1-order])
            total = 0
            for rotation in rotations:
                rotated = step(bytes(24)+body, inv(rotation))
                edge = bytes(v-24 for v in rotated[24:36])
                assert sorted(edge) == list(range(12))
                total += sum(suffixes.get(mul(prefix_inv, edge), 0)
                             for prefix_inv, _ in pairs[order])
            assert total == expected['stages23'][order].get('edge_tuples', 0)
            counts.append(total)
        rows.append(dict(slice=row['slice'], sample=row['sample'], edge_tuples=counts))
    print(json.dumps(dict(manifest_sha256=report['manifest_sha256'],
        total_edge_tuples=sum(sum(r['edge_tuples']) for r in rows),
        no_edge_match=[r for r in rows if not any(r['edge_tuples'])],
        scope='Edge projection only, both alternating orders and all 12 frames. '
              'No edge match excludes this four-run language at any cost for that body.',
        rows=rows), indent=2))


if __name__ == '__main__':
    main()
