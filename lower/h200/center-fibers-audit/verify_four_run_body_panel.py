"""Independently replay and count the saved body-panel witnesses."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from extend23 import check
from global_checker_guard_slice_seeds import S
from global_checker_route import A, End
from model import parity, solved, step


def main():
    manifest_path = HERE/'four-run-body-panel-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    report = json.loads((HERE/'four-run-body-panel.json').read_text())
    assert sha256(manifest_path.read_bytes()).hexdigest() == report['manifest_sha256']
    plan = (HERE.parent/'results/global-checker-guard-selected-slices.json').read_bytes()
    assert sha256(plan).hexdigest() == manifest['manifest_sha256']
    selected = [(r['side'], bytes.fromhex(o['representative']))
                for r in json.loads(plan)['rows'] for o in r['color_orbits']]
    raw = gzip.decompress((HERE/'four-run-body-panel.tsv.gz').read_bytes())
    assert sha256(raw).hexdigest() == report['ledger_sha256']
    corners = sorted(step(solved, p)[:24] for p in End(A).core)
    assert len(corners) == len(set(corners)) == 11520
    bodies = {}
    for row in manifest['bodies']:
        key = row['slice'], row['sample']
        assert key not in bodies
        body = bytes.fromhex(row['body'])
        assert len(body) == 36 and parity(body[:12]) == 0
        side, palette = selected[key[0]]
        assert side == row['side']
        assert bytes(body[i-24] for i in S[side]) == palette
        assert Counter(body[i-24] for i in S[1-side]) == Counter(solved[i] for i in S[1-side])
        bodies[key] = body
    counts, seen = defaultdict(Counter), set()
    for line in raw.decode().splitlines():
        sid, sample, corner, cost, word = line.split()
        key = int(sid), int(sample)
        index = int(corner)
        assert key in bodies and 0 <= index < len(corners)
        assert (key, index) not in seen
        seen.add((key, index))
        solution = [int(c, 16) for c in word]
        assert len(solution) == int(cost) <= 23
        check(corners[index]+bodies[key], solution, 23)
        counts[key][len(solution)] += 1
    assert len(report['rows']) == len(bodies) == 48
    for row in report['rows']:
        key = row['slice'], row['sample']
        hist = counts[key]
        assert {str(k): v for k, v in hist.items()} == row['cost_histogram']
        assert sum(v for k, v in hist.items() if k <= 21) == row['covered21']
        assert sum(hist.values()) == row['covered23']
    assert sum(row['covered21'] for row in report['rows']) == report['covered21']
    assert len(seen) == report['covered23']
    print(json.dumps(dict(bodies=len(bodies), dual_replayed=len(seen),
                          covered21=report['covered21'], covered23=report['covered23']), indent=2))


if __name__ == '__main__':
    main()
