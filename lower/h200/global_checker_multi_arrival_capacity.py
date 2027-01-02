"""Necessary multiplicities for a fixed B-finish, using prefix supply.

Each normalized prefix ending in A (or empty) enters at most one B block.
Opposite faces commute and every opposite pair meets A and B, so a trace
can move its terminal B turns into the finishing suffix. This is an upper
bound on available arrivals, not an enumeration of distinct arrivals.
The result is conditional on the existing block partition and B histogram.
"""
from itertools import accumulate
from math import factorial
from hashlib import sha256
import json

from global_checker_cells import HIST, ROOT


def report():
    ball = list(accumulate(HIST))
    size = ball[-1]
    blocks = ((factorial(12)//2)//(12*81)) * (factorial(12)//factorial(3)**4)**2
    assert size == 11520*81 and blocks*size == 31408133379194880000000
    # A reduced trace is a sequence of opposite-face axis blocks. Its
    # final block after removing the B suffix is a singleton A turn.
    exact = [1, 8, 96]
    for d in range(3, 24):
        exact.append(12*(exact[d-1]+exact[d-2]))
    supply = list(accumulate(exact))
    cuts = []
    # With no prefix shorter than d, each arrival covers <= ball[23-d].
    # At most supply[d-1] blocks can have a shorter prefix.
    for d in range(14, 24):
        radius = 23-d
        k = (size+ball[radius]-1)//ball[radius]
        cuts.append(dict(min_prefix=d, radius=radius, required=k,
                         blocks_at_least=max(0, blocks-supply[d-1])))
    # Frozen exact pair/triple obstructions. A two-arrival block with no
    # prefix <=13 must use two length-14 prefixes: radii (9,8) cannot cover.
    # A three-arrival block must use a prefix <=14: three radius-8 balls
    # cannot cover. Both statements use monotonicity of balls.
    evidence = {tag: (ROOT/f"global-checker-{tag}.txt").read_bytes()
                for tag in ("pairs", "three", "three-check")}
    pairs = {tuple(map(int, line.split()[1:3])): int(line.split()[3])
             for line in evidence["pairs"].decode().splitlines()
             if line.startswith("pair ")}
    assert pairs[9, 8] == 0 and pairs[9, 9] > 0
    for tag in ("three", "three-check"):
        assert evidence[tag].decode().splitlines()[-1] == f"eliminated {39464*size} covering 0"
    short13, through14 = supply[13], supply[14]
    cuts.extend([
        dict(required=3, blocks_at_least=max(0, blocks-short13-(through14-short13)//2),
             reason="pair radii 9,8 cannot cover"),
        dict(required=4, blocks_at_least=max(0, blocks-through14),
             reason="three radius-8 balls cannot cover"),
    ])
    # Layer-cake sum: every block contributes its number of arrivals.
    # For each k, retain the strongest cut with required >= k.
    levels = {1: blocks}
    for cut in cuts:
        k, n = cut["required"], cut["blocks_at_least"]
        levels[k] = max(levels.get(k, 0), n)
    levels = sorted(levels.items())
    total = 0
    last = 0
    for k, _ in levels:
        n = max(v for j, v in levels if j >= k)
        total += (k-last)*n
        last = k
    return dict(scope="Fixed B finish only; distinct cheapest arrivals per block; "
                      "ignores overlap and symmetry, hence necessary bounds only.",
                block_size=size, blocks=blocks, cuts=cuts,
                evidence_sha256={k:sha256(v).hexdigest() for k,v in evidence.items()},
                arrivals_at_least=total,
                mean_arrivals_numerator=total, mean_arrivals_denominator=blocks)


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
