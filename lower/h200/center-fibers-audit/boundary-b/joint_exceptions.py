"""Count starts losing every fixed-side entrance for a union of state orbits.

The six B controls are used as a test. Only B03 is known to need an exception.
No distance search is performed. Counts are conditional on the project's
universal two-turn entrance theorem and the frozen slice inventory.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, group_actions, identity, moves, step
from extend23 import check as physical_check
from single_target import check_solution

SIDE = (45, 46, 47, 48, 49, 50, 54, 55, 56, 57, 58, 59)
NAMES = ('B03', 'B04', 'B06', 'B09', 'B0a', 'B0d')
MANIFEST = H / 'results/global-checker-guard-selected-slices.json'
BYPASS_HASHES = {
    'B03-six.json': '9fc902f3d20bda1835577e4f299ae798efde124b120892400494d3962c6face0',
    'B03-extra.json': '8079bf0c8173edbcf73cb697d218519224b7f411df0abcc48c7cd868161299f0',
}


def inverse(p):
    return bytes(p.index(i) for i in range(len(p)))


def apply(x, g):
    p, c = g
    return step(c, step(x, p))


def palette(x):
    return bytes(x[i] for i in SIDE)


def rename_word(p, word):
    renaming = [moves.index(step(inverse(p), step(m, p))) for m in moves]
    return [renaming[m] for m in word]


def main():
    manifest = json.loads(MANIFEST.read_text())
    assert sha256(MANIFEST.read_bytes()).hexdigest() == '2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd'
    assert all(r['side'] == 0 for r in manifest['rows'])
    chosen = [bytes.fromhex(o['representative']) for r in manifest['rows'] for o in r['color_orbits']]
    group = group_actions()
    fixed = [(p, c) for p, c in group if {p[i] for i in SIDE} == set(SIDE)]
    assert len(group) == 576 and len(fixed) == 288 and len(chosen) == 24
    opposite = set(range(36, 60)) - set(SIDE)
    assert all({p[i] for i in SIDE} in (set(SIDE), opposite) for p, _ in group)
    # The paired action must preserve the move metric and solved frames.
    for p, c in group:
        assert {apply(f, (p, c)) for f in frames} == set(frames)
        assert {step(inverse(p), step(m, p)) for m in moves} == set(moves)
    owners = {}
    for j, z in enumerate(chosen):
        for p, c in fixed:
            q = bytes(c[z[SIDE.index(p[i])]] for i in SIDE)
            assert owners.setdefault(q, j) == j
    selected = set(owners)
    assert len(selected) == 6912
    cases = [bytes.fromhex((HERE / 'cases' / (n + '.tsv')).read_text().split()[1]) for n in NAMES]
    transports = [{apply(y, g): g for g in group} for y in cases]
    orbits = [set(t) for t in transports]
    assert all(len(o) == 576 for o in orbits)
    assert sum(map(len, orbits)) == len(set().union(*orbits))
    exceptional = [{x for x in o if palette(x) in selected} for o in orbits]
    assert all(len(o) == 288 for o in exceptional)
    slice_ids = []
    for e in exceptional:
        ids = {owners[palette(x)] for x in e}
        assert len(ids) == 1 and len({palette(x) for x in e}) == len(e)
        slice_ids.append(ids.pop())
    assert slice_ids[0] == 12
    # Each T-intersection is one orbit under the side-preserving group.
    representatives = []
    for e in exceptional:
        y = min(e)
        assert {apply(y, g) for g in fixed} == e
        representatives.append(y)
    labels = {x: i for i, e in enumerate(exceptional) for x in e}
    words = {identity: ()}
    for i, m in enumerate(moves):
        words.setdefault(m, (i,))
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            words.setdefault(step(a, b), (i, j))
    actions = set(words)
    assert len(actions) == 225
    backwards = [inverse(a) for a in sorted(actions)]
    forward = sorted(actions)
    seen = set()
    histogram = Counter()
    examples = {}
    certificates = []
    # Only B03 lacks a verified 21-turn word. Every other control can be
    # used as a direct two-turn entrance followed by its verified word.
    solutions = {}
    for i, name in enumerate(NAMES[1:], 1):
        w = json.loads((HERE / ('live-witness-' + name + '.json')).read_text())['witness']
        word = [int(c, 16) for c in w['solution']]
        assert check_solution(HERE / 'cases' / (name + '.tsv'), word, 21) == w
        solutions[i] = word
    # The review supplies six B03-only bypasses. Replay them and transport
    # them through the side-preserving group for use on the remaining starts.
    bypasses = {}
    for name, digest in BYPASS_HASHES.items():
        path = HERE / 'bound-inputs' / name
        assert sha256(path.read_bytes()).hexdigest() == digest
        for row in json.loads(path.read_text()):
            x = bytes.fromhex(row['start'])
            word = [int(c, 16) for c in row['word']]
            physical_check(x, word, 23)
            for p, c in fixed:
                z = apply(x, (p, c))
                assert z not in bypasses
                bypasses[z] = (p, word)
    assert len(bypasses) == 1728
    for y in representatives:
        # All starts within two moves of any deleted endpoint are represented
        # by these preimages and their side-preserving images.
        for a in backwards:
            x = step(y, a)
            if x in seen:
                continue
            images = {apply(x, g) for g in fixed}
            assert not images & seen
            seen.update(images)
            mask = 0
            other = False
            route = None
            for b in forward:
                z = step(x, b)
                if palette(z) not in selected:
                    continue
                if z in labels:
                    i = labels[z]
                    mask |= 1 << i
                    if i in solutions and route is None:
                        route = (b, z, i)
                else:
                    other = True
            assert mask
            if not other:
                histogram[mask] += len(images)
                examples.setdefault(mask, x.hex())
                if route is not None:
                    b, z, i = route
                    p, c = transports[i][z]
                    assert apply(cases[i], (p, c)) == z
                    word = list(words[b]) + rename_word(p, solutions[i])
                    via = NAMES[i]
                else:
                    assert mask == 1 and x in bypasses
                    p, original = bypasses[x]
                    word = rename_word(p, original)
                    via = 'B03 bypass'
                physical_check(x, word, 23)
                certificates.append(dict(start=x.hex(), orbit_size=len(images),
                                         arrivals=[n for j, n in enumerate(NAMES) if mask >> j & 1],
                                         via=via, word=''.join(format(m, 'x') for m in word)))
    # A start is lost for a deletion set J exactly when all its selected
    # arrivals belong to J. An arrival outside the six orbits protects it.
    def losses(mask):
        return sum(n for m, n in histogram.items() if m & mask == m)

    singles = {n: losses(1 << i) for i, n in enumerate(NAMES)}
    subset_counts = []
    for mask in range(1, 1 << len(NAMES)):
        names = [n for i, n in enumerate(NAMES) if mask >> i & 1]
        extra = losses(mask) - sum(singles[n] for n in names)
        subset_counts.append(dict(names=names, lost=losses(mask), joint_only=extra))
    pairs = []
    for i, a in enumerate(NAMES):
        for j in range(i):
            mask = (1 << i) | (1 << j)
            total = losses(mask)
            pairs.append(dict(names=[NAMES[j], a], lost=total,
                              joint_only=total - singles[NAMES[j]] - singles[a]))
    assert singles['B03'] == 1728
    assert all(r['joint_only'] == (36 if len(r['names']) == 6 else 0) for r in subset_counts)
    assert sum(c['orbit_size'] for c in certificates) == losses((1 << len(NAMES)) - 1)
    result = dict(
        manifest_sha256=sha256(MANIFEST.read_bytes()).hexdigest(),
        side=list(SIDE), controls=list(NAMES), actions=len(actions),
        named_slice_indices=dict(zip(NAMES, slice_ids)),
        b03_removed_per_literal_palette=1,
        candidate_states=len(seen), single_deletions=singles, pair_deletions=pairs,
        subset_counts=subset_counts,
        all_deleted=losses((1 << len(NAMES)) - 1),
        joint_only_all=sum(n for m, n in histogram.items() if m.bit_count() > 1),
        direct_23_via_known_21=sum(c['orbit_size'] for c in certificates if c['via'] != 'B03 bypass'),
        direct_23_via_b03_bypass=sum(c['orbit_size'] for c in certificates if c['via'] == 'B03 bypass'),
        certificates=certificates,
        lost_arrival_masks=[dict(names=[n for i, n in enumerate(NAMES) if m >> i & 1],
                                 count=n, example=examples[m]) for m, n in sorted(histogram.items())],
        scope='Fixed side 0, all 225 distinct actions of cost at most two. B04/B06/B09/B0a/B0d are deliberately hypothetical deletions with known 21-turn witnesses. No distance exclusion or global coverage is inferred.')
    return result


if __name__ == '__main__':
    print(json.dumps(main(), indent=2))
