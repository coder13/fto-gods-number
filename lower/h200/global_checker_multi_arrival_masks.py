"""Exact per-block union in K x (C3)^4 coordinates.

The caller supplies ball masks from the simultaneous eight-turn metric
and a K-relative lookup. Coordinates must use the same trit basis.
"""
from random import Random

TRITS = 81
FULL = (1 << TRITS) - 1
DIGIT = [[sum(1 << t for t in range(TRITS) if (t//w) % 3 == d)
          for d in range(3)] for w in (1, 3, 9, 27)]


def translate(mask, offset):
    """Translate a subset of (C3)^4 by the base-3 index offset."""
    assert 0 <= mask <= FULL and 0 <= offset < TRITS
    if not mask:
        return 0
    for w, digits in zip((1, 3, 9, 27), DIGIT):
        d = offset//w % 3
        if d == 1:
            mask = ((mask & (digits[0] | digits[1])) << w) | ((mask & digits[2]) >> (2*w))
        elif d == 2:
            mask = ((mask & (digits[1] | digits[2])) >> w) | ((mask & digits[0]) << (2*w))
    return mask


def union_masks(corner_count, relative, balls, arrivals, budget=23):
    """Return covered and hole masks indexed by target corner.

    balls[r][c] is the 81-bit mask of t with D_B(c,t) <= r.
    The last ball row may be reused for larger r only if it is complete
    for that radius. arrivals are (corner, trit, replayed_cost).
    """
    best = {}
    for c, t, cost in arrivals:
        assert 0 <= c < corner_count and 0 <= t < TRITS and cost >= 0
        if cost <= budget:
            best[c, t] = min(cost, best.get((c, t), cost))
    covered = [0] * corner_count
    for (c, t), cost in best.items():
        radius = min(budget-cost, len(balls)-1)
        for target in range(corner_count):
            covered[target] |= translate(balls[radius][relative(c, target)], t)
    return covered, [FULL ^ mask for mask in covered]


def test():
    def add(a, b):
        return sum(((a//w + b//w) % 3)*w for w in (1, 3, 9, 27))
    def neg(a):
        return sum((-(a//w) % 3)*w for w in (1, 3, 9, 27))
    for a in range(TRITS):
        for b in range(TRITS):
            assert translate(1 << a, b) == 1 << add(a, b)
    rng = Random(23)
    # Synthetic K=C5 and arbitrary monotone balls, independent direct union.
    balls = []
    masks = [0]*5
    for _ in range(7):
        masks = [m | rng.getrandbits(TRITS) for m in masks]
        balls.append(masks[:])
    for _ in range(40):
        arrivals = [(rng.randrange(5), rng.randrange(TRITS), rng.randrange(8))
                    for _ in range(12)]
        actual, holes = union_masks(5, lambda a,b: (b-a)%5, balls, arrivals, 6)
        expected = [0]*5
        for c in range(5):
            for t in range(TRITS):
                if any(cost <= 6 and (balls[6-cost][(c-a)%5] >>
                       add(t, neg(b))) & 1 for a,b,cost in arrivals):
                    expected[c] |= 1 << t
        assert actual == expected and holes == [FULL ^ m for m in expected]
    print("6561 trit translations and 40 synthetic union controls passed")


if __name__ == "__main__":
    test()
