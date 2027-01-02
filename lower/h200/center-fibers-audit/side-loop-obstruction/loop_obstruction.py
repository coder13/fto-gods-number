"""Opposite-center orbit obstruction for literal-side-preserving short loops.

Each loop is any physical word of length <= k whose action preserves the
specified side's literal colors. Intermediate states need not preserve them.
Only the induced permutation on the other 12 center sites is retained.
"""
from collections import Counter, deque
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import factorial, prod
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, identity, moves

SIDE = (45, 46, 47, 48, 49, 50, 54, 55, 56, 57, 58, 59)
OTHER = tuple(sorted(set(range(36, 60)) - set(SIDE)))
MANIFEST = H / 'results/global-checker-guard-selected-slices.json'
MANIFEST_SHA = '2d5b65991afa493ae649a6c415125f12c57c249ff163b02851ef6a5a36bed0dd'


@lru_cache(None)
def padding(n):
    return bytes(range(n, 256))


def mul(p, q):
    return q.translate(p + padding(len(p)))


def inv(p):
    out = bytearray(len(p))
    for i, x in enumerate(p):
        out[x] = i
    return bytes(out)


def parity(p):
    return sum(x > y for i, x in enumerate(p) for y in p[i + 1:]) % 2


def partition(z):
    return bytes(z.index(c) for c in z)


def center_words():
    ident = bytes(range(24))
    turns = [bytes(p[i] - 36 for i in range(36, 60)) for p in moves]
    assert all(sorted(p) == list(ident) for p in turns)
    seen, layer = {ident: 0}, {ident}
    sizes = [1]
    for depth in range(1, 5):
        layer = {mul(p, m) for p in layer for m in turns} - seen.keys()
        seen.update(dict.fromkeys(layer, depth))
        sizes.append(len(layer))
    assert sizes == [1, 16, 208, 2688, 34752]
    return seen, sizes


def check_full_projection(words):
    """Independent full-site BFS checks all projected minimum word lengths."""
    seen, layer = {identity: 0}, {identity}
    for depth in range(1, 5):
        layer = {mul(p, m) for p in layer for m in moves} - seen.keys()
        seen.update(dict.fromkeys(layer, depth))
    projected = {}
    for p, depth in seen.items():
        q = bytes(p[i] - 36 for i in range(36, 60))
        projected[q] = min(depth, projected.get(q, 99))
    assert projected == words
    return len(seen)


def five_turn_control(z, four_loops):
    # A single extra loop generates A12 together with the four-turn loops.
    word = (0, 12, 10, 4, 8)
    p = identity
    for m in word:
        p = mul(p, moves[m])
    assert bytes(z[SIDE.index(p[i])] for i in SIDE) == z
    other = bytes(OTHER.index(p[i]) for i in OTHER)
    assert other not in four_loops and not parity(other)
    order, chain = schreier(tuple(sorted({*four_loops, other})))
    assert order == factorial(12) // 2
    return dict(word=''.join(format(m, 'x') for m in word), opposite_action=list(other),
                generated_order=order, stabilizer_chain=list(chain))


def projected_loops(z, words, cap):
    out = {}
    for p, d in words.items():
        if d > cap:
            continue
        on_side = bytes(z[SIDE.index(p[i - 36] + 36)] for i in SIDE)
        if on_side != z:
            continue
        other = bytes(OTHER.index(p[i - 36] + 36) for i in OTHER)
        assert not parity(other)
        out[other] = min(d, out.get(other, 99))
    return out


@lru_cache(None)
def schreier(gens):
    """Exact group order via successive point stabilizers and Schreier's lemma."""
    ident = bytes(range(12))
    gs = set(gens) - {ident}
    chain = []
    for base in range(12):
        trans = {base: ident}
        queue = [base]
        for x in queue:
            for g in gs:
                y = g[x]
                if y not in trans:
                    trans[y] = mul(g, trans[x])
                    queue.append(y)
        chain.append(len(trans))
        gs = {mul(inv(trans[g[x]]), mul(g, t))
              for x, t in trans.items() for g in gs} - {ident}
        if not gs:
            break
    return prod(chain), tuple(chain)


def closure(gens):
    ident = bytes(range(12))
    found, queue = {ident}, [ident]
    for p in queue:
        for g in gens:
            q = mul(p, g)
            if q not in found:
                found.add(q)
                queue.append(q)
    return found


def cycles(p):
    seen, lengths = set(), []
    for i in range(len(p)):
        if i in seen:
            continue
        j, n = i, 0
        while j not in seen:
            seen.add(j)
            n += 1
            j = p[j]
        lengths.append(n)
    return tuple(sorted(lengths))


@lru_cache(None)
def fixed_colorings(cycle_type):
    dp = {(0, 0, 0, 0): 1}
    for length in cycle_type:
        nxt = Counter()
        for counts, n in dp.items():
            for color in range(4):
                if counts[color] + length <= 3:
                    v = list(counts)
                    v[color] += length
                    nxt[tuple(v)] += n
        dp = nxt
    return dp.get((3, 3, 3, 3), 0)


def orbit_count(gens, order):
    if order == factorial(12) // 2:
        # A12 is transitive on balanced colorings because their S12
        # stabilizer contains a transposition of equal-colored positions.
        return 1
    assert order <= 11520
    group = closure(gens)
    assert len(group) == order
    total = sum(fixed_colorings(cycles(p)) for p in group)
    assert total % order == 0
    return total // order


def explicit_orbits(gens):
    """Independent coloring BFS for the exceptional four-turn subgroup."""
    from operator import itemgetter
    turns = [itemgetter(*p) for p in gens if p != bytes(range(12))]
    seen, sizes = set(), Counter()
    for a in combinations(range(12), 3):
        for b in combinations(sorted(set(range(12)) - set(a)), 3):
            for c in combinations(sorted(set(range(12)) - set(a) - set(b)), 3):
                x = bytearray([3] * 12)
                for color, positions in enumerate((a, b, c)):
                    for i in positions:
                        x[i] = color
                x = bytes(x)
                if x in seen:
                    continue
                orbit, queue = {x}, [x]
                for z in queue:
                    for turn in turns:
                        y = bytes(turn(z))
                        if y not in orbit:
                            orbit.add(y)
                            queue.append(y)
                assert not seen & orbit
                seen.update(orbit)
                sizes[len(orbit)] += 1
    assert len(seen) == 369600
    return sizes


def side_distances():
    from operator import itemgetter
    turns = [itemgetter(*(SIDE.index(m[i]) for i in SIDE)) for m in moves]
    dist = {bytes(f[i] for i in SIDE): 0 for f in frames}
    queue = deque(dist)
    while queue:
        x = queue.popleft()
        for turn in turns:
            y = bytes(turn(x))
            if y not in dist:
                dist[y] = dist[x] + 1
                queue.append(y)
    assert len(dist) == 369600 and max(dist.values()) == 7
    return dist


def priced_projection_cover(loops):
    """Check an 82-anchor projected cover using at most four loops each."""
    from operator import itemgetter
    ident = bytes(range(12))
    distances, layer = {ident: 0}, {ident}
    for depth in range(1, 7):
        layer = {mul(p, q) for p in layer for q in loops} - distances.keys()
        distances.update(dict.fromkeys(layer, depth))
    assert len(distances) == 11520 and max(distances.values()) == 6
    ball = [itemgetter(*p) for p, d in distances.items() if d <= 4]
    missing = [itemgetter(*p) for p, d in distances.items() if d > 4]
    assert len(ball) == 11463 and len(missing) == 57
    turns = [itemgetter(*p) for p in sorted(loops) if p != ident]
    seen, anchors = set(), []

    def omitted(x, stabilizer):
        counts = Counter(bytes(turn(x)) for turn in missing)
        return {y for y, n in counts.items() if n == stabilizer}

    for a in combinations(range(12), 3):
        for b in combinations(sorted(set(range(12)) - set(a)), 3):
            for c in combinations(sorted(set(range(12)) - set(a) - set(b)), 3):
                x = bytearray([3] * 12)
                for color, positions in enumerate((a, b, c)):
                    for i in positions:
                        x[i] = color
                x = bytes(x)
                if x in seen:
                    continue
                orbit, queue = {x}, [x]
                for y in queue:
                    for turn in turns:
                        z = bytes(turn(y))
                        if z not in orbit:
                            orbit.add(z)
                            queue.append(z)
                assert not seen & orbit
                seen.update(orbit)
                stabilizer, rem = divmod(11520, len(orbit))
                assert not rem
                if stabilizer > 1:
                    chosen = next(y for y in sorted(orbit) if not omitted(y, stabilizer))
                    pair = [chosen]
                else:
                    first = min(orbit)
                    om = omitted(first, stabilizer)
                    second = next(y for y in sorted(orbit) if not om & omitted(y, stabilizer))
                    pair = [first, second]
                assert {bytes(turn(y)) for y in pair for turn in ball} == orbit
                anchors.extend(y.hex() for y in pair)
    assert len(seen) == 369600 and len(anchors) == 82
    return anchors


def budget_control(loops, orbit_sizes):
    """Exact opposite-color anchor count at budget 21 for slices 0 and 1."""
    assert Counter(loops.values()) == {0: 1, 4: 48}
    ident = bytes(range(12))
    seen, layer, layers = {ident: 0}, {ident}, [1]
    while layer:
        layer = {mul(p, q) for p in layer for q in loops} - seen.keys()
        seen.update(dict.fromkeys(layer, len(layers)))
        layers.append(len(layer))
    assert layers == [1, 48, 1261, 7334, 2819, 56, 1, 0]
    assert len(seen) == 11520 and orbit_sizes[11520] == 16
    bounds = []
    for r in range(6):
        ball = sum(layers[:r + 1])
        lower = sum(n * ((size + ball - 1) // ball) for size, n in orbit_sizes.items())
        bounds.append(dict(max_nontrivial_loops=r, group_ball=ball, anchors_lower=lower))
    assert bounds[-1]['anchors_lower'] == 82
    # The five-loop ball omits just one group element. Every nonfree color
    # orbit is covered from any anchor. Two distinct anchors cover each free
    # orbit, since their sole omitted colors differ.
    return dict(group_cayley_layers=layers, bounds=bounds, free_color_orbits=16,
                projected_anchors_exact_at_21=82,
                exactness='Free anchor colors, no prefix cost, opposite-center projection only.')


def main():
    assert sha256(MANIFEST.read_bytes()).hexdigest() == MANIFEST_SHA
    manifest = json.loads(MANIFEST.read_text())
    assert all(row['side'] == 0 for row in manifest['rows'])
    palettes = [bytes.fromhex(o['representative']) for r in manifest['rows'] for o in r['color_orbits']]
    assert len(palettes) == 24
    words, layers = center_words()
    full_site_words = check_full_projection(words)
    side_dist = side_distances()
    for m in moves:
        assert {m[i] for i in OTHER} == set(OTHER)
        assert not parity(bytes(OTHER.index(m[i]) for i in OTHER))
    rows, control, budget = [], None, None
    for i in range(0, 24, 2):
        assert partition(palettes[i]) == partition(palettes[i + 1])
        for cap in range(1, 5):
            loops = projected_loops(palettes[i], words, cap)
            assert loops == projected_loops(palettes[i + 1], words, cap)
            order, chain = schreier(tuple(sorted(loops)))
            count = orbit_count(tuple(loops), order)
            rows.append(dict(slices=[i, i + 1], max_loop_turns=cap,
                             projected_generators=len(loops), order=order,
                             stabilizer_chain=list(chain), opposite_color_orbits=count))
            if i == 0 and cap == 4:
                hist = explicit_orbits(tuple(loops))
                assert sum(hist.values()) == count and sum(k * v for k, v in hist.items()) == 369600
                control = dict(sorted(hist.items()))
                budget = budget_control(loops, hist)
    assert rows[3]['order'] == 11520 and rows[3]['opposite_color_orbits'] == 66
    control5 = five_turn_control(palettes[0], projected_loops(palettes[0], words, 4))
    assert control5 == five_turn_control(palettes[1], projected_loops(palettes[1], words, 4))
    distances = [side_dist[z] for z in palettes]
    assert distances[:2] == [4, 5] and all((21 - d) // 4 == 4 for d in distances[:2])
    anchors = priced_projection_cover(projected_loops(palettes[0], words, 4))
    return dict(manifest_sha256=MANIFEST_SHA, side=list(SIDE), center_word_layers=layers,
                full_site_words_checked=full_site_words, five_turn_transitivity_control=control5,
                four_turn_budget_control=budget,
                side_palette_distance_from_goals=distances,
                priced_four_loop_projected_anchors=anchors,
                minimum_anchors_by_cap={str(k): sum(r['opposite_color_orbits'] * len(r['slices'])
                                                   for r in rows if r['max_loop_turns'] == k)
                                        for k in range(1, 5)},
                balanced_opposite_colorings=369600, rows=rows,
                slice_0_four_turn_orbit_sizes=control,
                scope='Literal-side-preserving loops of at most k physical turns, concatenated arbitrarily. Other routes and free transports are outside the bound.')


if __name__ == '__main__':
    print(json.dumps(main(), indent=2))
