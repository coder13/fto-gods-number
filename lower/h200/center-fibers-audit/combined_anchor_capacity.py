"""Combine the two scoped orbit bounds without assuming disjoint routes."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    forward = json.loads((HERE/'anchor-orbit-capacity-middle6.json').read_text())
    reverse = json.loads((HERE/'reverse-anchor-capacity.json').read_text())
    assert forward['max_middle'] == reverse['max_middle'] == 6
    assert forward['full_slice'] == reverse['full_slice']
    pop = int(forward['full_slice'])
    rows = []
    for f, r in zip(forward['slices'], reverse['slices'], strict=True):
        assert (f['slice'], f['target']) == (r['slice'], r['target'])
        bounds = {}
        for radius in map(str, range(5)):
            for budget in ('21', '23'):
                a = int(f['radii'][radius][budget]['upper_by_middle'][-1])
                b = int(r['radii'][radius][budget]['upper_by_middle'][-1])
                bounds[f'{radius}_{budget}'] = str(min(pop, a+b))
        rows.append(dict(slice=f['slice'], bounds=bounds))
    summary = {}
    for radius in map(str, range(5)):
        for budget in ('21', '23'):
            key = f'{radius}_{budget}'
            counts = [int(row['bounds'][key]) for row in rows]
            summary[key] = dict(min_fraction=min(counts)/pop,
                                max_fraction=max(counts)/pop,
                                slices_excluded=sum(n < pop for n in counts))
    print(json.dumps(dict(full_slice=str(pop), max_middle=6,
        scope='Union bound for A-middle-B and B-middle-A; overlaps may occur.',
        summary=summary, slices=rows), indent=2))


if __name__ == '__main__':
    main()
