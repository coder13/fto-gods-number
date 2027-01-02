"""Count reusable Lean routing plans for the frozen 1,448 complete families.

Run from the repository root:
    python3 -B lower/h200/orbit_plan_count.py

Assume the separately verified catalogue, eight neighbours, solved body and
case-33 ledger are complete and disjoint up to symmetry. Keep their supplied
native body orientations. Only the body headers of the two full ledgers are read.
It neither replays ledgers nor generates certificates. The earlier symmetry
census covers the first 1,447 bodies, so add case 33 once in the cross-check.

With the same sorted corner table and action ordering, equal stabilizers give
identical representatives, images and Beneš routing data in emit_orbit_batch.
Share Small and Routed across those bodies. Stable, the base bound and the
representative word replay remain per-body obligations. Counts below use
Burnside's lemma on the 11,520 corner rows. The action indices are zero-based
positions in model.group_actions(), not Lean Symmetry.Index pairs.
"""
from collections import Counter
from functools import lru_cache
import gzip
import json
from operator import itemgetter
from pathlib import Path

from coverage_probe import selected_bodies
from model import corner_tree, group_actions, require, solved

ROOT = Path(__file__).resolve().parent / 'results'


def header(path):
    with gzip.open(path, 'rt') as f:
        version, text = f.readline().split()
    body = bytes.fromhex(text)
    require(version == 'FTO1' and len(body) == 36, 'unexpected ledger header')
    return body


def count():
    n, bodies = selected_bodies()
    require(n == len(bodies) == 1438, 'catalogue changed')
    manifest = json.loads((ROOT / 'neighbors-20261231/manifest.json').read_text())
    neighbors = manifest['certificates']
    require(len(neighbors) == 8, 'neighbour set changed')
    bodies.update(bytes.fromhex(row['body']) for row in neighbors)
    base = header(ROOT / 'solved-body.txt.gz')
    require(base == solved[24:], 'solved body mismatch')
    bodies.add(base)
    require(len(bodies) == 1447 and all(len(x) == 36 for x in bodies), 'body set changed')
    extra = header(ROOT / 'six-body33/ledger.txt.gz')
    sample = (ROOT / 'six-samples/eight33-c/words.tsv').read_text().splitlines()[0]
    i, state, _ = sample.split()
    require(i == '33' and extra == bytes.fromhex(state)[24:] and extra not in bodies,
            'case-33 body mismatch')

    group = group_actions()
    # Pull the 36 body sites, then apply the colour permutation to the raw
    # labels (which are still numbered from zero in the full alphabet).
    maps = [(itemgetter(*(j-24 for j in p[24:])), c + bytes(196)) for p, c in group]

    def stabilizer(body):
        return tuple(i for i, (pull, color) in enumerate(maps)
                     if bytes(pull(body)).translate(color) == body)

    plans = Counter(stabilizer(b) for b in sorted(bodies))
    census = json.loads((ROOT / 'symmetry-census.json').read_text())
    old = Counter({int(k): v for k, v in census['covered_body_classes_by_stabilizer'].items()})
    sizes = Counter()
    for h, multiplicity in plans.items():
        sizes[len(h)] += multiplicity
    require(sizes == old, 'body stabilizer census mismatch')
    last = stabilizer(extra)
    require(len(last) == 6, 'case-33 stabilizer')
    plans[last] += 1
    corners = sorted(corner_tree())
    require(len(corners) == 11520, 'corner table changed')

    @lru_cache(None)
    def fixed(i):
        p, c = group[i]
        pull = itemgetter(*p[:24])
        color = c + bytes(196)
        return sum(bytes(pull(x)).translate(color) == x for x in corners)

    lanes = {}
    for h in plans:
        reps, remainder = divmod(sum(fixed(i) for i in h), len(h))
        require(remainder == 0, 'nonintegral orbit count')
        lanes[h] = reps
    total = sum(plans[h] * lanes[h] for h in plans)
    require(total == sum(census['covered_full_state_classes_by_stabilizer'].values()) + lanes[last],
            'corner orbit census mismatch')
    corner_sets = {frozenset((group[i][0][:24], group[i][1][:8]) for i in h) for h in plans}
    largest = max(len(h) * lanes[h] for h in plans)
    require(largest <= 16384, 'routing capacity exceeded')
    families = sum(plans.values())
    return dict(families=families, action_sets=len(plans), corner_action_sets=len(corner_sets),
                distinct_actions=len(set().union(*plans)), representative_words=total,
                uncompressed_words=len(corners)*families, max_stacked_lanes=largest,
                by_order=[dict(order=k, families=sum(plans[h] for h in plans if len(h) == k),
                               plans=sum(len(h) == k for h in plans))
                          for k in sorted(set(map(len, plans)))],
                plans=[dict(order=len(h), families=plans[h], representatives=lanes[h],
                            action_indices=list(h))
                       for h in sorted(plans, key=lambda h: (len(h), h))])


if __name__ == '__main__':
    print(json.dumps(count(), indent=2))
