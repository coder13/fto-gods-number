"""Count whole right-checkerboard blocks and bound any single-anchor strategy."""
import json
from collections import Counter
from hashlib import sha256
from itertools import accumulate
from math import factorial

from global_checker_cells import ROOT, TOTAL, CORNERS, HIST, histogram, read, require


def least(hist, n, k):
    """Two equivalent prices for k selected items out of n copies of hist."""
    require(len(hist) == CORNERS and 0 <= k <= n*CORNERS, 'bad multiplicity')
    t = sorted(hist)[(k-1)//n] if k else 0
    deficit = sum(max(t-v, 0) for v in hist)
    price = k*t - n*deficit
    have = 0
    for v, count in sorted(Counter(hist).items()):
        take = min(k, n*count)
        have += v*take
        k -= take
    require(k == 0 and price == have, 'price disagreement')
    return dict(cutoff=t, deficit=deficit, blocks=price)


def end_counts(n):
    # Any shortest prefix to an orbit is empty or ends in a singleton A
    # turn. Its penultimate axis is one of three others. Prepend a singleton
    # (4 settings) or a double (4 settings). No cancellation across blocks.
    v = [1, 8, 96]
    for _ in range(3, n+1):
        v.append(12*(v[-1]+v[-2]))
    return v[:n+1]


def obstructions(total,prefix):
    raw = {tag:(ROOT/f'global-checker-{tag}.txt').read_bytes()
           for tag in ('pairs','three','three-check')}
    pairs = {}
    for line in raw['pairs'].decode().splitlines():
        if line.startswith('pair '):
            a,b,count,tested = map(int,line.split()[1:5])
            require((a,b) not in pairs and tested > 0, 'pair record')
            pairs[a,b] = count
    require(pairs[9,8] == 0 and pairs[9,9] == 63732 and pairs[10,8] == 6900,
            'pair obstruction')
    for tag,seed in [('three',3723),('three-check',927481)]:
        lines = raw[tag].decode().splitlines()
        require(lines[-3] == 'representatives 39464 third 933120' and
                lines[-2].startswith(f'seed {seed} masks 768 ') and
                lines[-1] == f'eliminated {39464*933120} covering 0', 'triple obstruction')
    # Each prefix is charged to one block. A block covered by one,
    # two or three entries needs respectively 3, 2 or 1 credits.
    # Credit one unit for every prefix count threshold it meets.
    a,b,c = prefix[12:15]
    return dict(evidence={k:sha256(v).hexdigest() for k,v in raw.items()},
                at_least_two=total-a, at_least_three=total-(b+c)//2,
                at_least_four=total-c, entries_at_least=4*total-a-b-c)


def summary(path=ROOT/'global-checker-eight.txt'):
    meta, rows = read(path)
    h = histogram((0,1,2,5))
    right = histogram((3,4,6,7))
    size = sum(map(sum, right))
    colours = factorial(12)//(factorial(3)**4)
    edge_classes = (factorial(12)//2)//(12*81)
    total = edge_classes*colours**2
    require(size == 933120 and total*size == TOTAL, 'partition')
    prefix = list(accumulate(end_counts(23)))
    ball = list(accumulate(HIST))
    require(min(sum(v[:9]) for v in right)==0 and max(sum(v[:8]) for v in right)==37,
            'corner obstruction')
    measured = []
    for r in range(11, -1, -1):
        # d turns for the middle, a turns for the first checkerboard.
        # The full B ball of radius r is affordable if a <= 23-d-r.
        levels = [least([sum(row[:24-d-r]) for row in h], n, k) for d,n,k,*_ in rows]
        count = sum(line['blocks'] for line in levels)
        require(count <= min(prefix[23-r],total), 'block capacity')
        require(not measured or count >= measured[-1]['at_least'], 'nonmonotone')
        measured.append(dict(radius=r, budget=23-r, at_least=count,
            outside_per_block=size-ball[r], normal_prefixes_at_most=prefix[23-r],
            levels=levels))
    require(measured[-1]['at_least'] == sum(row[2] for row in rows)*81, 'block accounting')
    # A separate capacity bound. Give each right block just its cheapest
    # arrival, then charge each of the disjoint distance layers separately.
    ceiling = sum(min(total,prefix[23-r])*HIST[r] for r in range(12))
    # If the final class is chosen per position, entries now carry a side.
    # Count every right ball, without relying on disjointness or a limit
    # on entries in one block. Each layer r is available on at most
    # 2*P(23-r) entries, where P is the cumulative normal-prefix count.
    def both_capacity(k):
        return sum(min(k,2*prefix[23-r])*v for r,v in enumerate(HIST))
    lo,hi = 0,2*total
    while lo < hi:
        mid = (lo+hi)//2
        if both_capacity(mid) < TOTAL:
            lo = mid+1
        else:
            hi = mid
    extra = 2*sum(HIST[r]*prefix[23-r] for r in range(9,12))
    require((lo-1)*ball[8]+extra < TOTAL <= both_capacity(lo),'either-side capacity')
    both = dict(entries_at_least=lo, base_per_entry=ball[8], upper_layers_at_most=extra,
                deficit_at_previous=TOTAL-both_capacity(lo-1))
    return dict(input_sha256=meta['sha256'], total_blocks=total,
                size=size, single_anchor_capacity=ceiling,
                fixed_finish=obstructions(total,prefix), either_finish=both, radii=measured)


if __name__ == '__main__':
    print(json.dumps(summary(), indent=2))
