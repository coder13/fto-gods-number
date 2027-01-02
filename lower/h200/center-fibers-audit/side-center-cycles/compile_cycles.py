"""Compile physical words for independent single-side center 3-cycles.

The cost is the length of the exhibited word. Corners and edges are tracked,
not required to be fixed. No full-state coverage is asserted.
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
H = HERE.parents[1]
sys.path.insert(0, str(H))
from model import group_actions, identity, moves, play, solved, undo
from audit_rows import physical_maps, physical_play
from positive import convert, stickers32

SIDE = (45, 46, 47, 48, 49, 50, 54, 55, 56, 57, 58, 59)
OTHER = tuple(i for i in range(36, 60) if i not in SIDE)
ID = bytes(range(12))


def mul(p, q):
    return q.translate(p + bytes(range(len(p), 256)))


def inverse(p):
    a = bytearray(len(p))
    for i, j in enumerate(p):
        a[j] = i
    return bytes(a)


def project(p, sites):
    return bytes(sites.index(p[i]) for i in sites)


def cycles(p):
    seen, out = set(), []
    for i in range(len(p)):
        if i in seen:
            continue
        j, n = i, 0
        while j not in seen:
            seen.add(j)
            n += 1
            j = p[j]
        if n > 1:
            out.append(n)
    return tuple(sorted(out))


def textword(w):
    return ''.join(format(m, 'x') for m in w)


def compile_side(fixed, active, double_word, bridge):
    # The length-four word fixes each center site on one side and makes
    # two disjoint 3-cycles on the other. Its conjugate product is a 3-cycle.
    g = play(identity, double_word)
    assert project(g, fixed) == ID and cycles(project(g, active)) == (3, 3)
    first = tuple(double_word) + tuple(undo(bridge)) + tuple(undo(double_word)) + tuple(bridge)
    a = play(identity, first)
    assert project(a, fixed) == ID and cycles(project(a, active)) == (3,)
    gm = [project(m, active) for m in moves]
    initial = project(a, active)
    # BFS of conjugates supplies a concrete physical word for every 3-cycle.
    words, queue = {initial: ()}, [initial]
    for p in queue:
        for m, turn in enumerate(gm):
            q = mul(inverse(turn), mul(p, turn))
            if q not in words:
                words[q] = words[p] + (m,)
                queue.append(q)
    assert len(words) == 440
    costs, corner_moved, edge_moved = Counter(), Counter(), Counter()
    both_fixed, samples, bank = 0, [], []
    geo = physical_maps()
    for p, conjugator in words.items():
        word = tuple(undo(conjugator)) + first + conjugator
        net = play(identity, word)
        assert project(net, fixed) == ID and project(net, active) == p
        assert cycles(p) == (3,)
        assert convert.project(physical_play(stickers32.SOLVED, word, geo)) == play(solved, word)
        nc = sum(net[i] != i for i in range(24))
        ne = sum(net[i] != i for i in range(24, 36))
        costs[len(word)] += 1
        corner_moved[nc] += 1
        edge_moved[ne] += 1
        both_fixed += int(nc == ne == 0)
        bank.append(dict(action=p.hex(), word=textword(word)))
    assert max(costs) <= 18
    bank.sort(key=lambda r: r['action'])
    return dict(double_word=textword(double_word), bridge=textword(bridge),
                first_3cycle_word=textword(first), count=len(bank),
                exhibited_word_lengths=dict(sorted(costs.items())),
                moved_corner_site_counts=dict(sorted(corner_moved.items())),
                moved_edge_site_counts=dict(sorted(edge_moved.items())),
                fixes_all_corner_and_edge_sites=both_fixed), bank


def reduce_adjacent(word):
    # Each face has order three, with m ^ 8 its inverse.
    out = []
    for m in word:
        if out and out[-1] % 8 == m % 8:
            a = out.pop()
            if a == m:
                out.append(m ^ 8)
        else:
            out.append(m)
    return tuple(out)


def pair_audit(banks):
    # Index by the full 24-corner-site action. Every compiled word fixes
    # all edge sites, so inverse corner actions cancel exactly at site level.
    entries = []
    for side, bank in banks.items():
        for r in bank:
            w = tuple(int(c, 16) for c in r['word'])
            p = play(identity, w)
            assert p[24:36] == identity[24:36]
            assert cycles(p[:24]) == (3, 3, 3, 3)
            entries.append((side, w, p))
    index = defaultdict(list)
    for entry in entries:
        index[entry[2][:24]].append(entry)
    lengths, raw_lengths = Counter(), Counter()
    best = None
    short = {}
    for s, w, p in entries:
        for t, v, q in index[inverse(p[:24])]:
            net = mul(p, q)
            assert net[:36] == identity[:36]
            if net[36:] == identity[36:]:
                continue
            reduced = reduce_adjacent(w + v)
            assert play(identity, reduced) == net
            if len(reduced) <= 23 and (net not in short or len(reduced) < len(short[net])):
                short[net] = reduced
            lengths[len(reduced)] += 1
            raw_lengths[len(w) + len(v)] += 1
            if best is None or len(reduced) < len(best['word']):
                best = dict(sides=[s, t], word=textword(reduced),
                            center_action=net[36:].hex())
    return dict(ordered_nontrivial_corner_cancelling_pairs=sum(lengths.values()),
                reduced_word_lengths=dict(sorted(lengths.items())),
                concatenated_word_lengths=dict(sorted(raw_lengths.items())),
                shortest_exhibited=best,
                pairs_with_reduced_length_at_most_23=sum(n for k, n in lengths.items() if k <= 23)), short


def symmetry_closure(short):
    # A paired symmetry conjugates each physical move to a physical move.
    # Colors are immaterial to the site permutation of a pure-center word.
    turns = {m: i for i, m in enumerate(moves)}
    out = {}
    for symmetry, _ in group_actions():
        inv = inverse(symmetry)
        rename = [turns[mul(inv, mul(m, symmetry))] for m in moves]
        assert sorted(rename) == list(range(16))
        for p, w in short.items():
            q = mul(inv, mul(p, symmetry))
            word = reduce_adjacent(tuple(rename[m] for m in w))
            for action, witness in ((q, word), (inverse(q), tuple(undo(word)))):
                if action == identity:
                    continue
                if action not in out or (len(witness), witness) < (len(out[action]), out[action]):
                    out[action] = witness
    signatures, costs, active = Counter(), Counter(), Counter()
    bank = []
    geo = physical_maps()
    for p, w in sorted(out.items()):
        assert p[:36] == identity[:36] and len(w) <= 23
        assert play(identity, w) == p
        assert convert.project(physical_play(stickers32.SOLVED, w, geo)) == play(solved, w)
        a, b = cycles(project(p, SIDE)), cycles(project(p, OTHER))
        signatures[str((a, b))] += 1
        costs[len(w)] += 1
        active[sum(p[i] != i for i in range(36, 60))] += 1
        bank.append(dict(centers=p[36:].hex(), word=textword(w)))
    return dict(count=len(bank), exhibited_word_lengths=dict(sorted(costs.items())),
                side_cycle_signatures=dict(sorted(signatures.items())),
                moved_center_site_counts=dict(sorted(active.items()))), bank


def main():
    assert __debug__
    results, banks = {}, {}
    for name, fixed, active, dw, br in (
        ('side1', SIDE, OTHER, (3, 4, 11, 12), (2,)),
        ('side0', OTHER, SIDE, (0, 1, 8, 9), (6,)),
    ):
        results[name], banks[name] = compile_side(fixed, active, dw, br)
    pairs, short = pair_audit(banks)
    closure, pure_bank = symmetry_closure(short)
    output = dict(scope='Exhibited costs are upper bounds, not shortest distances. The pure bank fixes all corner and edge sites.',
                  sides=results, pair_audit=pairs, pure_center_closure=closure,
                  pure_center_bank=pure_bank, bank=banks)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
