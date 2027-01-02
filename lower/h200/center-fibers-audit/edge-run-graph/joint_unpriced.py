"""Check four six-run certificates for all edge/center projections in hard edges.

Corner actions and turn prices are unrestricted. The certificate uses a fixed
edge-trit sequence and independent checkerboard core actions.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from operator import itemgetter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import frames, group_actions, identity, moves, play
from audit_rows import physical_maps, physical_play
from positive import convert, stickers32

BOARDS = ((0, 1, 2, 5), (3, 4, 6, 7))
SIDES = ((45, 46, 47, 48, 49, 50, 54, 55, 56, 57, 58, 59),
         (36, 37, 38, 39, 40, 41, 42, 43, 44, 51, 52, 53))
I = bytes(range(12))


def mul(p, q):
    return q.translate(p + bytes(range(len(p), 256)))


def inv(p):
    a = bytearray(len(p))
    for i, j in enumerate(p):
        a[j] = i
    return bytes(a)


def project(p, sites):
    return bytes(sites.index(p[i]) for i in sites)


def act(x, p):
    return bytes(itemgetter(*p)(x))


def closure(gens):
    seen, queue = {I}, [I]
    for p in queue:
        for g in gens:
            q = mul(p, g)
            if q not in seen:
                seen.add(q)
                queue.append(q)
    return seen


def core_kernel(board, sites, passive):
    # Every commutator in this board fixes edges and the passive center sites.
    # The normal closure of these commutators supplies the complete core.
    full = [moves[f] for f in board]
    untouched = tuple(range(24, 36)) + passive
    for p in full:
        assert {p[i] for i in untouched} == set(untouched)
        assert {p[i] for i in sites} == set(sites)
    for p in full:
        for q in full:
            assert all(mul(p, q)[i] == mul(q, p)[i] for i in untouched)
    gs = [project(p, sites) for p in full]
    conj = {mul(mul(a, b), mul(inv(a), inv(b))) for a in gs for b in gs} - {I}
    queue = list(conj)
    for p in queue:
        for g in gs:
            q = mul(inv(g), mul(p, g))
            if q not in conj:
                conj.add(q)
                queue.append(q)
    core, kernel = closure(gs), closure(conj)
    assert len(core) == 11520 and kernel == core and len(conj) == 160
    return gs


def palette_orbits(sites, gens):
    labels = sorted({f[i] for f in frames for i in sites})
    assert len(labels) == 4
    ids, sizes = {}, []
    gets = [itemgetter(*g) for g in gens]
    pos = set(range(12))
    for a in combinations(range(12), 3):
        for b in combinations(sorted(pos - set(a)), 3):
            for c in combinations(sorted(pos - set(a) - set(b)), 3):
                x = bytearray([labels[3]] * 12)
                for col, ss in zip(labels, (a, b, c)):
                    for j in ss:
                        x[j] = col
                x = bytes(x)
                if x in ids:
                    continue
                n, q = len(sizes), [x]
                ids[x] = n
                for y in q:
                    for get in gets:
                        z = bytes(get(y))
                        if z not in ids:
                            ids[z] = n
                            q.append(z)
                        else:
                            assert ids[z] == n
                sizes.append(len(q))
    assert len(ids) == sum(sizes) == 369600 and len(sizes) == 66
    return ids, sizes


def trit_word(board, h):
    out = []
    for f in board:
        t, h = h % 3, h // 3
        if t:
            out.append(f if t == 1 else f + 8)
    assert h == 0
    return out


def main():
    assert __debug__
    cert = json.loads((HERE / 'joint-input.json').read_text())['rows']
    reps = [bytes.fromhex(r['edge']) for r in cert]
    hard = {bytes.fromhex(line.split()[0]) for line in (HERE / 'hard.tsv').read_text().splitlines()}
    edge_image = lambda x, p, c: bytes(c[24 + x[p[i] - 24]] - 24 for i in range(24, 36))
    covered = {edge_image(x, p, c) for x in reps for p, c in group_actions()}
    assert covered == hard and len(hard) == 864
    turn_index = {m: i for i, m in enumerate(moves)}
    for p, c in group_actions():
        pi = inv(p)
        ren = [turn_index[mul(pi, mul(m, p))] for m in moves]
        assert {ren[f] % 8 for f in BOARDS[0]} in map(set, BOARDS)
        assert {p[i] for i in SIDES[0]} in map(set, SIDES)
        assert all(bytes(c[f[p[i]]] for i in range(60)) in frames for f in frames)
    geo = physical_maps()
    geo_goals = {convert.project(y): y for r in stickers32.frames()
                 if (y := bytes(stickers32.SOLVED[i] for i in r))}
    assert set(geo_goals) == set(frames)
    checks = []
    for side, sites in enumerate(SIDES):
        gens = core_kernel(BOARDS[side], sites, SIDES[1 - side])
        ids, sizes = palette_orbits(sites, gens)
        trits = [project(play(identity, trit_word(BOARDS[1 - side], h)), sites)
                 for h in range(81)]
        for j, f in enumerate(BOARDS[1 - side]):
            assert trits[3 ** j] == project(moves[f], sites)
            assert trits[2 * 3 ** j] == project(moves[f + 8], sites)
        allbits = (1 << len(sizes)) - 1

        @lru_cache(None)
        def advance(bits, h):
            if bits == allbits:
                return allbits
            get, out = itemgetter(*trits[h]), 0
            for x, o in ids.items():
                if bits >> o & 1:
                    out |= 1 << ids[bytes(get(x))]
                    if out == allbits:
                        break
            return out

        counts = []
        for row in cert:
            hs, start, goal = row['edge_trits'], row['start_board'], row['goal']
            z = bytes(frames[goal][i] for i in sites)
            if start == side:
                bits = 1 << ids[z]
                for j in (1, 3):
                    bits = advance(bits, hs[j])
            else:
                bits = 1 << ids[act(z, trits[hs[0]])]
                for j in (2, 4):
                    bits = advance(bits, hs[j])
            assert bits == allbits
            counts.append(bits.bit_count())
        checks.append(dict(core_order=11520, core_color_orbits=len(sizes),
                           orbit_size_histogram=dict(sorted(Counter(sizes).items())),
                           saturated_orbits_by_certificate=counts))
    rows = []
    for row in cert:
        word = [m for j, h in enumerate(row['edge_trits'])
                for m in trit_word(BOARDS[row['start_board'] ^ (j % 2)], h)]
        start = frames[row['goal']]
        end = play(start, word)
        assert bytes(i - 24 for i in end[24:36]).hex() == row['edge']
        assert convert.project(physical_play(geo_goals[start], word, geo)) == end
        rows.append(dict(edge=row['edge'], edge_trit_word_turns=len(word),
                         edge_trits=row['edge_trits'], goal=row['goal'],
                         start_board=row['start_board']))
    print(json.dumps(dict(scope='Any balanced pair of center palettes and the specified edge; corners and move cost unrestricted.',
                          hard_edges_covered_by_symmetry=len(hard), sides=checks,
                          certificates=rows), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
