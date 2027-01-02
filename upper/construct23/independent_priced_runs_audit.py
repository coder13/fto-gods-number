"""Light native count for IndependentPricedRuns.lean. No product expansion."""
from collections import Counter
from itertools import product
from physical_tail_match import Shell, TIPS, solved, play, B, SHIFT


def main():
    sh = Shell()
    signatures = Counter(
        tuple(solved[TIPS[2][(row >> (4*i)) & 15]] for i in range(12))
        for row in sh.rows)
    assert len(signatures) == 11520 and set(signatures.values()) == {1}
    edges = tuple(range(24, 36))
    middle = [tuple(solved[i] for i in edges)]
    middle += [tuple(play(solved, (m,))[i] for i in edges) for m in B]
    assert len(set(middle)) == 9
    # Check the physical read of representative words against the table.
    import random
    for c in random.Random(945).sample(range(11520), 32):
        row = sh.rows[c]
        perm = tuple((row >> (4*i)) & 15 for i in range(12))
        word = sh.witness(c, 0, 11)
        assert len(word) <= 11
        state = play(solved, word)
        assert tuple(state[i] for i in TIPS[2]) == tuple(
            solved[TIPS[2][perm[i]]] for i in range(12))
    print("distinct centre signatures:", len(signatures))
    print("distinct middle edge signatures:", len(set(middle)))
    print("physical signature controls: 32")
    print("conditional indexed product:", len(signatures)*len(set(middle))*11520)
    short = [c for c in range(11520) if sh.hit(c, 0, 10)]
    assert len(short) == 11520
    middle3 = {tuple(play(solved, word)[i] for i in edges)
               for n in range(4) for word in product(B, repeat=n)}
    assert len(middle3) == 65
    print("radius-ten shell indices:", len(short))
    print("radius-three middle edge signatures:", len(middle3))
    print("priced 10+3+10 product:", len(short)**2 * len(middle3))
    print("No whole-slice or historical novelty claim.")


if __name__ == "__main__":
    main()
