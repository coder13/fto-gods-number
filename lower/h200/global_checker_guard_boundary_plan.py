"""Prepare complete single-target decisions without launching a search."""
import json
from global_checker_guard_slice_seeds import ROOT, transform
from model import group_actions, play, solved
from single_target import variants, LAYERS, NORMAL, read_case
from tempfile import TemporaryDirectory
from pathlib import Path


def main():
    rows = json.loads((ROOT/'results/global-checker-guard-boundary.json').read_text())['rows']
    w = tuple(int(c,16) for c in json.loads(
        (ROOT/'results/single-target/A23.json').read_text())['result']['scramble'])
    a = play(solved,w)
    group = group_actions()
    records = []
    for i,r in enumerate(rows):
        t = transform(bytes.fromhex(r['state']), *group[r['control_transport']])
        pairs = [(m,n) for m in range(16) for n in range(16) if play(a,(m,n)) == t]
        assert pairs
        pair = min(pairs)
        scramble = w+pair
        assert play(solved,scramble) == t
        name = f'boundary{i}'
        records.append((name,t,scramble,len(variants(t))))
    path = ROOT/'results/global-checker-guard-boundary-cases.tsv'
    lines = [f"{name}\t{t.hex()}\t{''.join(format(m,'x') for m in w)}"
             for name,t,w,_ in records]
    path.write_text('\n'.join(lines)+'\n')
    # read_case independently replays the input in both native and physical models.
    with TemporaryDirectory() as td:
        for line in lines:
            f = Path(td)/'case.tsv'
            f.write_text(line+'\n')
            read_case(f)
    base = sum(LAYERS)
    left = base*(1+NORMAL[2])
    right = base*(1+NORMAL[3])
    return dict(scope='Planned native 10+11 decision, not executed. Counts are '
                      'lifted arrival incidences before repeated bucket reads, not runtime.',
        split=dict(base=8,left_tail=2,right_tail=3,depth=21),
        targets=[dict(id=name,orientations=n,source_scramble_turns=len(w),
                      left_arrivals=n*left,right_arrivals=right,
                      total_arrivals=n*left+right) for name,t,w,n in records],
        reference_A22_arrivals=2*base*(1+NORMAL[3]),
        input_file=path.name)


if __name__ == '__main__':
    print(json.dumps(main(),indent=2))
