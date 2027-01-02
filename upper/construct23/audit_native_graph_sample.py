"""Audit selected archived graph arcs against exported Lean edge actions.

Usage: python3 -B audit_native_graph_sample.py ACTIONS CENSUS ARCS
The archived arcs are little-endian int32 in axis-major order.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import moves  # noqa: E402


def main(actions_path, census_path, arcs_path):
    actions = []
    for line in Path(actions_path).read_text().splitlines():
        r, c, p, q = line.split('\t')
        p, q = (tuple(map(int, x.split(','))) for x in (p, q))
        assert sorted(p) == sorted(q) == list(range(12))
        actions.append(((int(r), int(c)), p, q))
    assert len(actions) == 576 and len({g for g, _, _ in actions}) == 576
    axes = [(0, 7), (1, 6), (2, 3), (4, 5)]
    turns = [m for a, b in axes for m in (a, a+8, b, b+8)]
    selected = (0, 1, 2, 3, 1000, 100000)
    reps = {}
    with Path(census_path).open() as f:
        for i, line in enumerate(f):
            if i in selected:
                key, stab = line.split()
                reps[i] = (bytes(int(x, 16) for x in key), int(stab))
    assert set(reps) == set(selected)
    records = []
    for i, (edge, stab) in reps.items():
        images = [bytes(q[edge[p[j]]] for j in range(12)) for _, p, q in actions]
        assert min(images) == edge
        assert images.count(edge) == stab
        for slot, m in enumerate(turns):
            moved = bytes(edge[moves[m][24+j]-24] for j in range(12))
            best, g = min((bytes(q[moved[p[j]]] for j in range(12)), g)
                          for g, p, q in actions)
            records.append(dict(source=i, edge=''.join(format(x, 'x') for x in edge),
                                move=m, slot=slot, destination=''.join(format(x, 'x') for x in best),
                                symmetry=g))
    wanted = {r['destination'] for r in records}
    ids = {}
    with Path(census_path).open() as f:
        for i, line in enumerate(f):
            key = line.split()[0]
            if key in wanted:
                assert key not in ids
                ids[key] = i
    assert set(ids) == wanted
    with Path(arcs_path).open('rb') as f:
        for r in records:
            f.seek(4*(16*r['source']+r['slot']))
            actual, = struct.unpack('<i', f.read(4))
            assert actual == ids[r['destination']], (r, actual)
            r['destination_id'] = actual
    print(json.dumps(dict(scope='six selected source rows, sixteen turns each',
                          sources=list(selected), arcs=len(records), records=records), indent=2))


if __name__ == '__main__':
    main(*sys.argv[1:])
