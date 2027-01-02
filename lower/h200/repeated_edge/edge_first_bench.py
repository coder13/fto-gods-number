"""Compare exact edge-first keys with the full 576-action reference."""
import argparse
import hashlib
import json
from pathlib import Path
from random import Random
import time

from edge_first_canonical import EdgeFirst, reference
from pooled_two_turn_closure import ACTIONS
from model import solved, moves, play, step


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--roots',type=int,default=128)
    a=p.parse_args()
    if a.output.exists() or a.roots<1:
        p.error('fresh output and positive root count required')
    rng=Random(20270101)
    roots=[solved]+[play(solved,[rng.randrange(len(moves)) for _ in range(23)])
                    for _ in range(a.roots)]
    # Include all images of the solved state to exercise nonfree stabilizers,
    # and several images of each ordinary root to exercise transporters.
    roots+= [step(c+bytes(196),step(solved,p)) for p,c in ACTIONS]
    states=roots+[step(c+bytes(196),step(x,p))
                  for x in roots[1:17] for p,c in ACTIONS[::48]]
    # Repeated edges with different centre/corner states exercise the cache.
    for x in roots[1:17]:
        for _ in range(8):
            states.append(x)
    t=time.perf_counter()
    expected=[reference(x) for x in states]
    reference_s=time.perf_counter()-t
    impl=EdgeFirst()
    t=time.perf_counter()
    actual=[impl.key(x) for x in states]
    cold_s=time.perf_counter()-t
    if actual!=expected:
        raise ValueError('canonical keys, orbit mass or transporter mismatch')
    t=time.perf_counter()
    warm=[impl.key(x) for x in states]
    warm_s=time.perf_counter()-t
    if warm!=expected:
        raise ValueError('warm cache mismatch')
    report=dict(scope='CPU canonicalization of deterministic legal states. '
                      'No new coverage or GPU timing.',
                states=len(states),distinct_states=len(set(states)),
                reference_seconds=reference_s,edge_first_cold_seconds=cold_s,
                edge_first_warm_seconds=warm_s,cache=impl.min_edge.cache_info()._asdict(),
                keys_sha256=hashlib.sha256(b''.join(x[0] for x in expected)).hexdigest())
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
