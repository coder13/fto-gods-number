"""Finite labelled-permutation capacity bound for short slack propagation."""
import argparse
import json
from collections import Counter
from pathlib import Path

from model import identity, play, require


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot', type=Path)
    a = p.parse_args()
    # A move acts by a fixed permutation of the 60 labelled sites. Enumerate
    # distinct such permutations, including the empty sequence.
    layers = [{identity}]
    for depth in range(2):
        layers.append(layers[-1] | {
            play(t, (m,)) for t in layers[-1] for m in range(16)
        })
    sizes = [len(s) for s in layers]
    require(sizes == [1, 17, 225], 'labelled radius counts changed')
    seeds = (a.snapshot / 'region64' / 'solutions.tsv').read_text().splitlines()
    lengths = Counter(len(line.split('\t')[2]) for line in seeds)
    require(all(21 <= n <= 23 for n in lengths), 'unsupported slack')
    capacity = sum(count * sizes[23-n] for n, count in lengths.items())
    audit = json.loads((a.snapshot / 'region-neighbors' / 'audit.json').read_text())
    require(audit['verified_classes'] <= capacity, 'capacity violation')
    census = json.loads((a.snapshot / 'burnside.json').read_text())['full_state_orbits']
    print(json.dumps({
        'labelled_ball_sizes': sizes,
        'seed_lengths': dict(sorted(lengths.items())),
        'sum_of_ball_upper_bounds': capacity,
        'observed_distinct_classes': audit['verified_classes'],
        'capacity_attained': audit['verified_classes'] == capacity,
        'full_symmetry_classes': census,
        'minimum_seeds_if_each_has_at_most_two_slack': (census + sizes[2]-1)//sizes[2],
        'scope': 'Capacity upper bound only. Assumes move-conjugating symmetry; no global coverage or novelty claim.'
    }, indent=2))


if __name__ == '__main__':
    main()
