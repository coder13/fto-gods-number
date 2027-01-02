"""Apply the B03 deletion to the frozen joint route-capacity bound.

The native census values are premises. This checks their hashes, common
denominators, orbit accounting and the union-bound arithmetic.
"""
from pathlib import Path
from hashlib import sha256
import csv
import json

HERE = Path(__file__).resolve().parent
INPUT = HERE / 'bound-inputs'
HASHES = {
    'selected.csv': '28d8c52470df48436eb3eccef318d348b1d8b6f6d3638753155d24a334421d12',
    'terminal-residual-21.csv': 'dc50bf762d7a6dbb2ff93f2f0e438859b6b5a7739d0dd39ce5ef525d397c4077',
}
V = 1_019_744_590_233_600_000


def main():
    for name, digest in HASHES.items():
        assert sha256((INPUT / name).read_bytes()).hexdigest() == digest
    with (INPUT / 'selected.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['runs'] == '7' and int(r['selected_index']) >= 0]
    assert len(rows) == 24
    runs = {}
    for r in rows:
        i, n, population = map(int, (r['selected_index'], r['upper_tuples'], r['population']))
        assert i not in runs and population == 288 * V and n % 288 == 0
        runs[i] = n // 288
    with (INPUT / 'terminal-residual-21.csv').open() as f:
        residual = {int(r['slice']): int(r['min_outside']) for r in csv.DictReader(f)}
    assert set(runs) == set(residual) == set(range(24))
    deletion = json.loads((HERE / 'joint-exceptions.json').read_text())
    assert deletion['b03_removed_per_literal_palette'] == 1
    removed_slice = deletion['named_slice_indices']['B03']
    assert removed_slice == 12
    result = []
    for i in range(24):
        assert 0 <= runs[i] <= V and 0 <= residual[i] <= V
        before = max(0, residual[i] - runs[i])
        removed = int(i == removed_slice)
        result.append(dict(slice=i, removed=removed, outside_both_before=before,
                           outside_both_after=max(0, before - removed)))
    return dict(input_sha256=HASHES, slice_population=V,
                minimum_after=min(r['outside_both_after'] for r in result), slices=result,
                scope='Conditional on the frozen native bounds. One literal slice loses one B03 state. The excluded route union is at most seven runs or a head of at most 16 followed by one terminal run, at total cost at most 21.')


if __name__ == '__main__':
    print(json.dumps(main(), indent=2))
