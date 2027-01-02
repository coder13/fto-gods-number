"""Upper bound on coloured suffix union for one-interruption checkerboard language."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from global_checker_fixed13_ceiling import normal_counts
from global_checker_face_transversal import mul
from global_checker_route import A, B
from model import identity, moves, require, solved


def short_control():
    gens = [moves[i] for f in B for i in (f, f+8)]
    depths = {identity: 0}
    front = [identity]
    for d in range(1, 5):
        nxt = []
        for x in front:
            for g in gens:
                y = mul(x, g)
                if y not in depths:
                    depths[y] = d
                    nxt.append(y)
        front = nxt
    only = {mul(solved, u): d for u, d in depths.items()}
    shallow = [(u, d) for u, d in depths.items() if d <= 3]
    # At budget four, the two B-runs together have length at most three.
    best = dict(only)
    for f in A:
        for a in (f, f+8):
            for u, du in shallow:
                for v, dv in shallow:
                    if du+dv > 3:
                        continue
                    y = mul(solved, mul(mul(u, moves[a]), v))
                    best[y] = min(best.get(y, 99), du+dv+1)
    return [sum(d <= n for d in best.values()) for n in range(5)]


def run():
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td)/'count'
        source = Path(__file__).with_suffix('.cpp')
        subprocess.run(['c++','-O3','-std=c++17',str(source),'-o',str(exe)],check=True)
        line = subprocess.check_output([str(exe)],
            input=' '.join(str(x) for m in (*moves, solved) for x in m), text=True)
    tag, orbits, starts, *values = line.split()
    require(tag == 'union', 'output format')
    caps = list(map(int, values))
    require(len(caps)==12 and all(a<=b for a,b in zip(caps,caps[1:])), 'cumulative counts')
    require(caps[:5] == short_control(), 'direct coloured control')
    prefixes = sum(normal_counts(12))
    population = 31408133379194880000000
    return dict(normalization_keys=int(orbits), source_occurrences=int(starts),
                suffix_union_caps=caps, prefix_scramble_cap=prefixes,
                position_population=population,
                both_sides_upper=2*prefixes*caps[-1],
                upper_fraction=2*prefixes*caps[-1]/population,
                scope='Upper bound on the colored suffix union for the given language; '
                      'prefix multiplication and side summation are upper bounds. '
                      'Native computation, not a Lean proof or a diameter certificate.')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    result=run()
    out=json.dumps(result,indent=2)+'\n'
    if args.output:
        with args.output.open('x') as f:f.write(out)
    print(out,end='')
