"""Check native trace enumeration against an unpruned shallow oracle."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import identity, moves, play
from native_body_paths import enumerate_paths


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    root=bytes(range(24,60))
    rng=Random(20270101)
    # Legal body permutations, then move to projected colourings.
    from model import solved, step
    root=solved[24:]
    def walk(s,w):
        if w:yield s
        if len(w)==4:return
        for m in range(16):
            yield from walk(step(solved[:24]+s,moves[m])[24:],w+(m,))
    # Sample endpoints from unrestricted paths, including non-normal spellings.
    targets=set()
    for _ in range(200):
        w=tuple(rng.randrange(16) for _ in range(rng.randrange(1,5)))
        targets.add(play(solved,w)[24:])
    expected=set()
    def oracle(s,n):
        if n and s in targets:expected.add(s)
        if n==4:return
        for m in range(16):
            oracle(step(solved[:24]+s,moves[m])[24:],n+1)
    oracle(root,0)
    paths,stats=enumerate_paths(root,targets,4,1000000)
    actual={play(solved,w)[24:] for w in paths}
    if root in targets:actual.add(root)  # The native scanner reports nonempty paths only.
    if actual!=expected:raise ValueError(f'unpruned endpoint mismatch {len(expected-actual)} missing, {len(actual-expected)} extra')
    result=dict(depth=4,unpruned_targets=len(expected),native_targets=len(actual),
                native_stats=stats,scope='Shallow projected endpoint equality, not global completeness.')
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
