"""Offline opening-order heuristic for split-4 orbit searches.

For each edge site and centre site count suffixes on which the current
two labels match one of the twelve goals. Sum those marginal counts.
This does not estimate joint probabilities exactly. Never remove a shard,
count a witness, or infer an exclusion from this score.
"""
from functools import lru_cache
from itertools import product
from model import allow, frames, moves, play, require, solved, stabilizer
from prefix23 import words
from run import parse, ways

PAIRS = tuple(product(range(24,36),range(36,60)))
INDEX = {pair:i for i,pair in enumerate(PAIRS)}
PULL = tuple(tuple(INDEX[p[i],p[j]] for i,j in PAIRS) for p in moves)
BLOCKED = tuple(tuple(n for n in range(16) if not allow[16*m+n]) for m in range(16))
LABELS = tuple(product(range(24,36),range(36,44)))


def permitted(rows):
    total = [sum(col) for col in zip(*rows)]
    result = []
    for blocked in BLOCKED:
        a,b,*rest = [rows[n] for n in blocked]
        v = [t-x-y for t,x,y in zip(total,a,b)]
        for r in rest:
            v = [x-y for x,y in zip(v,r)]
        result.append(v)
    return result + [total]


@lru_cache(None)
def tables(depth):
    require(depth>=1,'positive suffix depth')
    classes = {}
    lookup = {}
    for a,b in LABELS:
        goals = tuple(sum(f[i]==a and f[j]==b for f in frames) for i,j in PAIRS)
        if goals not in classes:
            # The sticker presently at site i moves to inverse_m[i].
            rows = [goals]*16
            for _ in range(depth):
                rows = permitted([[rows[m][k] for k in PULL[m^8]] for m in range(16)])
            classes[goals] = rows
        lookup[a,b] = classes[goals]
    return lookup


def score(state, last, depth):
    t = tables(depth)
    return sum(t[state[i],state[j]][last][k] for k,(i,j) in enumerate(PAIRS))/ways(last,depth)


TAILS = tuple(words(3))


def ranked(base,depth,ids):
    """Return the same shard ids sorted by decreasing score, orbit mode only."""
    first = stabilizer(base)[1]
    root = play(solved,parse(base))
    def key(idx):
        m,k = divmod(idx,len(TAILS))
        w = (first[m],)+TAILS[k]
        return -score(play(root,w),w[-1],depth-4)
    return sorted(ids,key=key)
