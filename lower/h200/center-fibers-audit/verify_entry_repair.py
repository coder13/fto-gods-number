"""Replay saved repair witnesses and check their block/slice coordinates."""
from collections import Counter
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from entry_pair_certificate import entry
from extend23 import check
from global_checker_guard_slice_seeds import S
from global_checker_route import B, End
from model import frames, play, step


def main():
    report = json.loads((HERE/'entry-repair-visible3.json').read_text())
    holes = gzip.decompress((HERE/'entry-repair-visible3-holes.tsv.gz').read_bytes())
    source = HERE.parent/'results/family-wave/mixed-aligned/receipts.tsv'
    assert sha256(source.read_bytes()).hexdigest() == report['receipts_sha256']
    lines = source.read_text().splitlines()
    manifest = HERE.parent/'results/global-checker-guard-selected-slices.json'
    assert sha256(manifest.read_bytes()).hexdigest() == report['manifest_sha256']
    plan = json.loads(manifest.read_text())
    targets = [bytes.fromhex(o['representative'])
               for row in plan['rows'] for o in row['color_orbits']]
    end = End(B)
    entries, seen, counts = {}, set(), Counter()
    def verify(row, limit):
        line, sid, t, c = (int(row[k]) for k in ('receipt_line', 'slice', 'trit', 'core'))
        if line not in entries:
            token, variant, *_ = lines[line-1].split()
            entries[line] = entry(int(token), int(variant), physical=False)[0]
        x = entries[line]
        z = bytes.fromhex(row['state'])
        assert step(step(x, end.core[c]), end.trit[t]) == z
        assert bytes(z[i] for i in S[0]) == targets[sid]
        assert z not in seen
        seen.add(z)
        word = [int(m, 16) for m in row['solution']]
        goal = check(z, word, limit)
        assert play(z, word) in frames
        if 'goal_frame' in row:
            assert frames.index(goal) == row['goal_frame']
        counts[line, sid, t, limit] += 1
    for row in report['samples'] + report['shortlex_witnesses']:
        verify(row, 21)
    hole_count = 0
    for row in csv.DictReader(io.StringIO(holes.decode()), delimiter='\t'):
        assert len(row['solution']) == int(row['best_cost'])
        verify(row, 23)
        hole_count += 1
    assert hole_count == report['holes']
    keys = set()
    for row in report['rows']:
        key = row['receipt_line'], row['slice'], row['trit']
        assert key not in keys
        keys.add(key)
        assert counts[key+(23,)] == 11520-row['new']
    assert sum(row['new'] for row in report['rows']) == report['totals']['new']
    assert report['totals']['new'] + hole_count == report['totals']['states']
    print(json.dumps(dict(dual_replayed=len(seen), unresolved_at_21=hole_count,
                          holes_sha256=sha256(holes).hexdigest()), indent=2))


if __name__ == '__main__':
    main()
