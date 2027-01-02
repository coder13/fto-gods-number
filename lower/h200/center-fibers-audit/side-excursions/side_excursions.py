"""Bound short side-changing excursions in the selected-palette route grammar.

All actions are physical 60-site permutations. A nonidentity net action is
required. The output is a projection bound, not a distance certificate.
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from operator import itemgetter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, group_actions, identity, moves

SIDE = (45, 46, 47, 48, 49, 50, 54, 55, 56, 57, 58, 59)
OTHER = tuple(i for i in range(36, 60) if i not in SIDE)
MANIFEST = H / 'results/global-checker-guard-selected-slices.json'
B03 = HERE.parent / 'boundary-b/cases/B03.tsv'
MANIFEST_SHA = '2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd'
B03_SHA = '19b0ff3e6abca8922a83bb6dbfce8ffcabb0fe31473ff5e2f340ceea84563ee7'
PAD = bytes(range(60, 256))


def mul(p, q):
    return q.translate(p + PAD)


def inverse(p):
    out = bytearray(len(p))
    for i, j in enumerate(p):
        out[j] = i
    return bytes(out)


def project(p, sites):
    return bytes(sites.index(p[i]) for i in sites)


def apply(x, p):
    return bytes(itemgetter(*p)(x))


def inputs():
    assert sha256(MANIFEST.read_bytes()).hexdigest() == MANIFEST_SHA
    assert sha256(B03.read_bytes()).hexdigest() == B03_SHA
    rows = json.loads(MANIFEST.read_text())['rows']
    assert all(r['side'] == 0 for r in rows)
    zs = [bytes.fromhex(o['representative']) for r in rows for o in r['color_orbits']]
    assert len(zs) == len(set(zs)) == 24
    selected = [set(), set()]
    for p, c in group_actions():
        s = 0 if p[SIDE[0]] in SIDE else 1
        u = (SIDE, OTHER)[s]
        assert {p[i] for i in u} == set(SIDE)
        for z in zs:
            selected[s].add(bytes(c[z[SIDE.index(p[i])]] for i in u))
    assert list(map(len, selected)) == [6912, 6912]
    for m in moves:
        assert {m[i] for i in SIDE} == set(SIDE)
        assert {m[i] for i in OTHER} == set(OTHER)
    return zs, selected


def color_index():
    labels = sorted({f[i] for f in frames for i in OTHER})
    assert len(labels) == 4
    rank = {}
    positions = set(range(12))
    for a in combinations(range(12), 3):
        for b in combinations(sorted(positions - set(a)), 3):
            for c in combinations(sorted(positions - set(a) - set(b)), 3):
                x = bytearray([labels[3]] * 12)
                for color, ss in zip(labels, (a, b, c)):
                    for i in ss:
                        x[i] = color
                rank[bytes(x)] = len(rank)
    assert len(rank) == 369600
    return rank


def shortest_positive():
    # A positive shortest word is sufficient for each nonempty leg.
    seen, layer = {}, set(moves)
    for d in range(1, 4):
        layer -= seen.keys()
        seen.update(dict.fromkeys(layer, d))
        layer = {mul(p, m) for p in layer for m in moves}
    assert Counter(seen.values()) == {1: 16, 2: 209, 3: 2688}
    return seen


def calculate(zs, selected, rank):
    words = shortest_positive()
    # For a given palette v keep the two cheapest distinct full actions q
    # satisfying z[q^{-1}] = v. At most one is forbidden by p q = identity.
    near = []
    for z in zs:
        n = {}
        for p, d in sorted(words.items(), key=lambda t: t[1]):
            a = apply(z, project(inverse(p), SIDE))
            choices = n.setdefault(a, [])
            if len(choices) < 2:
                choices.append((d, p))
        near.append(n)
    costs = [bytearray([255]) * len(rank) for _ in zs]
    for p, d in words.items():
        p0 = project(p, SIDE)
        back = inverse(project(p, OTHER))
        ip = inverse(p)
        eligible = []
        for i, z in enumerate(zs):
            v = apply(z, p0)
            e = next((n for n, q in near[i].get(v, ()) if q != ip), 255)
            if d + e <= 4:
                eligible.append((i, d + e))
        if not eligible:
            continue
        pre = [rank[apply(t, back)] for t in selected[1]]
        for i, cost in eligible:
            row = costs[i]
            for j in pre:
                if cost < row[j]:
                    row[j] = cost
    return costs


def raw_audit(zs, selected, rank, costs):
    """Independent raw words and split enumeration, including nonshortest words."""
    prefixes = [{} for _ in zs]
    leaves = Counter()

    def walk(p, path):
        d = len(path)
        if d >= 2:
            leaves[d] += 1
            if p != identity:
                for i, z in enumerate(zs):
                    if apply(z, project(p, SIDE)) != z:
                        continue
                    for prefix in path[:-1]:
                        v = project(prefix, OTHER)
                        prefixes[i][v] = min(d, prefixes[i].get(v, 255))
        if d < 4:
            for m in moves:
                q = mul(p, m)
                walk(q, path + [q])

    walk(identity, [])
    assert leaves == {2: 256, 3: 4096, 4: 65536}
    for i, ps in enumerate(prefixes):
        rebuilt = bytearray([255]) * len(rank)
        for p, d in ps.items():
            back = inverse(p)
            get = itemgetter(*back)
            for t in selected[1]:
                j = rank[bytes(get(t))]
                if d < rebuilt[j]:
                    rebuilt[j] = d
        assert rebuilt == costs[i], ('raw audit mismatch', i)


def main():
    zs, selected = inputs()
    rank = color_index()
    costs = calculate(zs, selected, rank)
    raw_audit(zs, selected, rank, costs)
    b = bytes.fromhex(B03.read_text().split()[1])
    images = {bytes(c[b[p[i]]] for i in range(60)) for p, c in group_actions()}
    matches = [y for y in images if bytes(y[i] for i in SIDE) == zs[12]]
    assert len(matches) == 1
    w = bytes(matches[0][i] for i in OTHER)
    bcost = costs[12][rank[w]]
    m = 11520 * 239500800
    rows = []
    for i, row in enumerate(costs):
        h = Counter(row)
        assert sum(h.values()) == len(rank)
        missing = h[255]
        # B03 deletes one physical state in slice 12. If it is in the
        # obstruction, subtract it. Its whole orbit has one state per slice.
        deletion = int(i == 12 and bcost == 255)
        rows.append(dict(slice=i, min_excursion_histogram={
            str(k): v for k, v in sorted(h.items()) if k != 255},
            no_nonidentity_excursion_le4=missing,
            full_states_without_excursion_lower=missing * m - deletion))
    print(json.dumps(dict(
        route='nonempty p then nonempty q, p visits selected opposite side, pq restores literal z; full 60-site action pq is nonidentity',
        max_turns=4, full_states_per_opposite_coloring=m,
        manifest_sha256=MANIFEST_SHA, b03_sha256=B03_SHA,
        b03_opposite_coloring=w.hex(), b03_excursion_cost_le4=None if bcost == 255 else bcost,
        raw_word_split_audit='all 24 complete cost arrays match',
        rows=rows), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
