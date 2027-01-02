"""Exhaustively check intersection of full labelled checkerboard subgroups."""
import argparse
import json
from pathlib import Path
from time import perf_counter

from global_checker_route import A, B
from model import identity, moves, require


def elements(faces):
    generators = [moves[m] for f in faces for m in (f, f+8)]
    found = {identity}
    queue = [identity]
    for p in queue:
        table = p + bytes(256-len(p))
        for m in generators:
            q = m.translate(table)
            if q not in found:
                found.add(q)
                queue.append(q)
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    start = perf_counter()
    left = elements(A)
    right = elements(B)
    common = left & right
    require(len(left) == len(right) == 933120, 'subgroup orders')
    require(common == {identity}, 'nontrivial subgroup intersection')
    report = dict(left_order=len(left), right_order=len(right),
                  intersection_order=len(common), product_size=len(left)*len(right),
                  seconds=perf_counter()-start,
                  scope='Full 60-labelled-site permutations, not coloured states or symmetry classes.')
    out = json.dumps(report, indent=2)+'\n'
    if a.output:
        a.output.write_text(out)
    print(out, end='')


if __name__ == '__main__':
    main()
