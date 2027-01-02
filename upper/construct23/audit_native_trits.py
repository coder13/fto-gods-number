"""Compare kernel-defined trit words with the archived producer's price table.

Usage: python3 -B audit_native_trits.py NATIVE_TSV PAIR_IN [STRESS_LIFT_IN STRESS_JSON]
This checks action and pricing conventions. It does not certify BFS distances.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'lower/h200'))
from model import identity, play  # noqa: E402


def main(native, pair, stress=None, stress_json=None):
    data = Path(pair).read_bytes()
    start = 12 + 36 * 11520
    faces = (3, 4, 6, 7)
    centres = [36 + 3*f + j for f in faces for j in range(3)]
    prices = []
    lines = Path(native).read_text().splitlines()
    assert len(lines) == 81
    for expected, line in enumerate(lines):
        t, ms, perm = line.split('\t')
        assert int(t) == expected
        word = list(map(int, ms.split(','))) if ms else []
        permutation = bytes(map(int, perm.split(',')))
        wanted = [m for j, f in enumerate(faces)
                  for m in ([] if expected//3**j % 3 == 0 else
                            [f] if expected//3**j % 3 == 1 else [f+8])]
        assert word == wanted and len(word) <= 4
        assert permutation == play(identity, word)
        offset = start + expected * (12 + 11520)
        centre_action = data[offset:offset+12]
        assert centre_action == bytes(centres.index(permutation[j]) for j in centres)
        distances = data[offset+12:offset+12+11520]
        assert len(distances) == 11520 and max(distances) < 255
        prices.append([sum(d+q <= 9 for d in distances) for q in range(10)])
    if stress:
        rows = [list(map(int, line.split())) for line in Path(stress).read_text().splitlines()]
        assert len(rows) == 81 and all(len(row) == 11 for row in rows)
        # Each row is an edge setting and ten cost-layer offers. Reindexing
        # trits preserves the sum; each source's retained block count scales it.
        assert stress_json is not None
        blocks = sum(row['new'] for row in json.loads(Path(stress_json).read_text())['rows'])
        for q in range(10):
            assert sum(row[q+1] for row in rows) == blocks * sum(p[q] for p in prices)
    paths = [native, pair] + ([stress, stress_json] if stress else [])
    hashes = {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}
    print(json.dumps(dict(trits=81, native_action_matches=81,
                          centre_action_matches=81, prices_t0_by_q=prices[0],
                          total_prices_by_q=[sum(p[q] for p in prices) for q in range(10)],
                          stress_totals_match=bool(stress), sha256=hashes,
                          bfs_distances_independently_verified=False), indent=2))


if __name__ == '__main__':
    main(*sys.argv[1:])
