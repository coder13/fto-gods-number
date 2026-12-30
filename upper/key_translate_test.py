"""Verify the lost words and the pruning condition at their first return."""
from itertools import product
from pathlib import Path

from convert import frames, initial, move_maps
from key_pages import A
from ring_targets import GROUP, read, shifted, transform


def apply(state, word):
    for move in word:
        state = bytes(move_maps[move](state))
    return state


def check(words):
    # Reconstruct the same target membership as key_search.cpp build_graph.
    start = (17 + len(frames)) * 60 + 36
    raw = Path('native-key.bin').read_bytes()
    bases = [raw[j:j+60] for j in range(start, start + 27*60, 60)]
    rings = {shifted(s, d) for s in bases for d in range(81)}
    assert len(rings) == 27 * 81

    def target(s):
        return any(read(transform(g, s)) in rings for g in GROUP)

    # Find all shortest A endings of a five-turn block on the full 60 sites.
    identity = bytes(range(60))
    shorter = {apply(identity, w) for n in range(5) for w in product(A, repeat=n)}
    ends = {}
    for w in product(A, repeat=5):
        ends.setdefault(apply(identity, w), {})[w[-1]] = w

    for word in words:
        assert len(word) == 13 and word[0] not in A and word[6] not in A
        assert all(m in A for m in word[1:6])
        perm = apply(identity, word[1:6])
        assert perm not in shorter
        jump = word[6]
        def commutes(m):
            return apply(identity, [m, jump]) == apply(identity, [jump, m])

        # Native jump entry tests the actual last turn. The old GPU test
        # rejected if *any* shortest spelling ended opposite the jump.
        assert not commutes(word[5])
        alt = next(w for m, w in ends[perm].items() if commutes(m))
        moved = word[:1] + bytes(alt[:4]) + bytes([jump, alt[-1]]) + word[7:]
        assert apply(identity, word) == apply(identity, moved)
        for w, d in ((word, 6), (moved, 5)):
            assert target(apply(initial, w[:d]))
            assert not any(target(apply(initial, w[:j])) for j in range(d+1, 13))
            assert target(apply(initial, w))
    print(len(words), 'seven-turn excursions become eight after commuting')
