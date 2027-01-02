"""Measure mandatory and empirical FTO checkpoints. Run with python3 -B global_gate.py."""
from collections import Counter
from operator import itemgetter
import json
from body_census import A, B
from extend23 import order_six
from model import frames, group_actions, moves, play, require, solved, step, undo, tables
from run import ways
from six_generic_witnesses import samples

N = 31408133379194880000000
C = 369600
PALETTES = [sorted(A), sorted(B)]
PULL = [itemgetter(*sites) for sites in PALETTES]


def palette_graph():
    # Fold either centre palette into A, simultaneously keeping its frame and
    # its colour action. Each symmetry must preserve all moves and goals.
    tables()
    a = PALETTES[0]
    maps = []
    for p, c in group_actions():
        side = PALETTES.index(sorted(p[j] for j in a))
        target = PALETTES[side]
        maps.append((side, itemgetter(*(a.index(p[i]) for i in target)),
                     c + bytes(196)))
        require({c[solved[i]] for i in a} == {solved[i] for i in target},
                'colour projection')
    ts = [itemgetter(*(a.index(m[i]) for i in a)) for m in moves]
    index = [{}, {}]
    reps, graph, dist = [], [], []

    def insert(x, d):
        if x in index[0]:
            return index[0][x]
        k = len(reps)
        reps.append(x)
        dist.append(d)
        for side, get, tr in maps:
            y = bytes(get(x)).translate(tr)
            require(index[side].setdefault(y, k) == k, 'overlapping classes')
        return k

    insert(bytes(PULL[0](solved)), 0)
    for k, x in enumerate(reps):
        graph.append({insert(bytes(t(x)), dist[k]+1) for t in ts})
    require(len(reps)==1396 and len(index[0])==len(index[1])==C, 'incomplete palette')
    require(all(index[j][bytes(get(f))]==0 for f in frames for j,get in enumerate(PULL)),
            'frame projection')
    require(all(i in graph[j] and abs(dist[i]-dist[j])<=1
                for i, row in enumerate(graph) for j in row), 'bad layer')
    sizes = Counter(index[0].values())
    require(sizes==Counter(index[1].values()) and sizes[0]==12, 'frame count')
    return index, dist, sizes, graph


def entry_masks(index, dist, graph):
    # For an exact first crossing both palettes must have the SAME available
    # turn back to above the threshold. Check every directed projection edge.
    sides = []
    for sites, ids in zip(PALETTES, index):
        turns = [itemgetter(*(sites.index(m[i]) for i in sites)) for m in moves]
        equal = [Counter() for _ in range(max(dist)+1)]
        higher = [Counter() for _ in equal]
        for x,k in ids.items():
            d = dist[k]
            ys = [ids[bytes(t(x))] for t in turns]
            require(set(ys)==graph[k], 'inconsistent quotient')
            ds = [dist[j] for j in ys]
            require(d==0 or min(ds)==d-1, 'missing descent')
            equal[d][sum(1<<i for i,v in enumerate(ds) if v>d)] += 1
            if d:
                higher[d-1][sum(1<<i for i,v in enumerate(ds) if v>=d)] += 1
        for d in range(len(equal)):
            higher[d][65535] += sum(sum(c.values()) for c in equal[d+2:])
        sides.append((equal,higher))
    return sides


def common(a,b):
    # Subset sums count rows whose masks miss every turn in a given mask.
    if len(a)*len(b)<1000000:
        return sum(x*y for i,x in a.items() for j,y in b.items() if i&j)
    tab = [b[i] for i in range(65536)]
    for k in range(16):
        bit = 1<<k
        for i in range(65536):
            if i&bit:
                tab[i] += tab[i^bit]
    n = sum(b.values())
    return sum(x*(n-tab[65535^i]) for i,x in a.items())


def gates(dist, sizes, graph, masks):
    result = []
    for d in range(1,max(dist)+1):
        inside = sum(sizes[i] for i,v in enumerate(dist) if v<d)
        layer = [i for i,v in enumerate(dist) if v==d]
        # First descent from above d must land on a row with a higher neighbour.
        entry = [i for i in layer if any(dist[j]==d+1 for j in graph[i])]
        at = sum(sizes[i] for i in layer)
        e = sum(sizes[i] for i in entry)
        def population(pairs):
            x, rem = divmod(N*pairs, C*C)
            require(rem==0,'nonintegral count')
            return x
        (a,aa),(b,bb) = masks
        require(sum(a[d].values())==sum(b[d].values())==at and
                sum(aa[d].values())==sum(bb[d].values())==C-inside-at,
                'layer count')
        pairs = common(a[d],b[d]) + common(a[d],bb[d]) + common(aa[d],b[d])
        require(pairs <= (C-inside)**2-(C-inside-e)**2, 'first entrance count')
        result.append(dict(level=d, shapes=len(layer), rows=at,
            first_entry_shapes=len(entry), first_entry_rows=e,
            starts_above=population((C-inside-at)**2),
            layer_positions=population((C-inside)**2-(C-inside-at)**2),
            first_entry_positions=population(pairs)))
    return result


def packed(rows):
    # Each path in a disjoint packing forces a different shape in any hitting set.
    used = set()
    chosen = []
    for i, group in sorted(enumerate(rows), key=lambda pair:(len(pair[1]),pair[0])):
        if group.isdisjoint(used):
            used.update(group)
            chosen.append(i)
    require(sum(len(rows[i]) for i in chosen)==len(used),'bad packing')
    return len(chosen)


def experiment(index, dist, words):
    windows = []
    turns = [Counter() for _ in range(max(dist)+1)]
    hits = Counter()
    middle_exact = Counter()
    for x,w in words:
        require(len(w)==23 and play(x,w) in frames, 'solution replay')
        group = set()
        first = {}
        for i in range(24):
            pair = [index[j][bytes(get(x))] for j,get in enumerate(PULL)]
            d = min(dist[k] for k in pair)
            if i==0:
                initial = d
            if 10<=i<=13:
                group.update(pair)
                if i==11:
                    middle_exact.update(set(pair))
            for k in range(d, initial):
                if k not in first:
                    require(k==d,'skipped layer')
                    first[k]=i
            if i<23:
                x = step(x,moves[w[i]])
        require(len(first)==initial,'no entry')
        for k,i in first.items():
            turns[k][i]+=1
        hits.update(group)
        windows.append(group)
    def summary(counts):
        n = sum(counts.values())
        median = next(i for i in range(24) if 2*sum(counts[j] for j in range(i+1))>=n)
        return dict(start_above=n, lower_median=median, middle=sum(counts[i] for i in range(10,14)),
                    late_20_or_21=counts[20]+counts[21])
    return dict(paths=len(windows), first_entry={k:summary(t) for k,t in enumerate(turns) if t},
                turn11_shapes=len(middle_exact), middle_shapes=len(hits), most_common_hits=max(hits.values()),
                middle_at_most_one=sum(any(dist[k]<=1 for k in g) for g in windows),
                disjoint_windows=packed(windows))


def main():
    index, dist, sizes, graph = palette_graph()
    masks = entry_masks(index,dist,graph)
    six = [(play(solved,w),undo(w)) for _,w in order_six() if len(w)==23]
    generic = samples()
    require(len(six)==340 and len(generic)==49437,'frozen sample size')
    ball = sum(ways(-1,d) for d in range(13))
    print(json.dumps(dict(positions=N, radius12_word_bound=ball,
        universal_full_positions_min=(N+ball-1)//ball, layers=gates(dist,sizes,graph,masks),
        six=experiment(index,dist,six),generic=experiment(index,dist,generic.items())),
        indent=2))


if __name__=='__main__':
    main()
