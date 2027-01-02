"""Check direct body coverage of the selected lower-search families.

The comparison includes all 576 native position/colour transformations.
It does not count states reachable by spending extra moves from a family.
A missing body is demonstrated by a legal path from solved.
"""
import argparse
import csv
import json
from pathlib import Path

from model import frames, group_actions, moves, play, solved
from run import parse
from target_ledger import catalogue_bases


def selected_bodies():
    root=Path(__file__).resolve().parent/'results/pilot24'
    with (root/'index-at-handoff.tsv').open() as f:
        pilot={int(r['family']):bytes.fromhex(r['native_body_hex'])
               for r in csv.DictReader(f,delimiter='\t')}
    with (root/'queue.tsv').open() as f:
        queue={int(r['family']) for r in csv.DictReader(f,delimiter='\t')}
    if set(pilot)&queue:
        raise ValueError('overlapping family IDs')
    catalogue=catalogue_bases()
    bodies=set(pilot.values())
    bodies.update(play(solved,parse(catalogue[i]))[24:] for i in queue)
    if any(len(b)!=36 for b in bodies):
        raise ValueError('invalid body')
    return len(pilot)+len(queue),bodies


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    count,bodies=selected_bodies()
    # A body contains values at sites 24..59. Both permutations preserve
    # that block. Apply the same native action as model.stabilizer.
    # c maps labels, so index with original labels, not body offsets.
    transforms=[(tuple(p[24:]),c) for p,c in group_actions()]
    orbit=set()
    for b in bodies:
        state=solved[:24]+b
        for positions,colours in transforms:
            orbit.add(bytes(colours[state[j]] for j in positions))
    witness=None
    words=[[m] for m in range(len(moves))]
    words.extend([m,n] for m in range(len(moves)) for n in range(len(moves)))
    for w in words:
        s=play(solved,w)
        if s not in frames and s[24:] not in orbit:
            witness={'path':w,'state_hex':s.hex(),'body_hex':s[24:].hex()}
            break
    def stabilizer(b):
        state=solved[:24]+b
        return sum(bytes(c[state[j]] for j in p[24:])==b for p,c in group_actions())
    from collections import Counter
    distribution=Counter(stabilizer(b) for b in bodies)
    if witness is not None:
        witness['body_stabilizer_size']=stabilizer(bytes.fromhex(witness['body_hex']))
    report={'selected_stabilizer_sizes':dict(sorted(distribution.items())),
            'selected_family_ids':count,'distinct_bodies':len(bodies),
            'native_transformations':len(transforms),'distinct_transformed_bodies':len(orbit),
            'outside_witness':witness,
            'scope':'direct body membership under native transformations only'}
    if a.output:
        with a.output.open('x') as f: json.dump(report,f,indent=2); f.write('\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
