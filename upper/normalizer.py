"""A limit on putting some of the nine entrance turns at the solved end.

Run 'python3 upper/normalizer.py data/upper/joint.bin' from the repository root
after joint.rs. Omit the argument for the word search and single-side bound.

Write positions as pullbacks on labelled sites with colours applied on the left.
Try to build a position as p^-1 t v, up to rotation, where t is any trapezoid
target on either checkerboard and |p|+|v| <= 9. Require p to send each solved
centre triple onto a whole centre triple. This makes left multiplication by p
well-defined and bijective on ordinary positions. For this family, a 23-turn
finish for t suffices regardless of how that finish permutes identical centres.
Rotations can pass through words by conjugation and T includes all frames.

The bound below counts positions that cannot admit this decomposition. It uses
the external AE layer and joint counts. It imposes no lower bound on actual
solution lengths or on methods that exploit specific labelled finish words.
"""
import sys
from array import array
from collections import Counter, defaultdict
from convert import initial, rows

ID = bytes(range(60))
MOVES, FRAMES = rows[:16], rows[16:]
A = (0, 1, 2, 5)
CENTRES = tuple(36 + 3*f for f in A)
EDGES = tuple(tuple(i for i in range(24, 36) if MOVES[f][i] != i) for f in A)
# Spatial AE projections, one checkerboard. See upper/results/run.log.
LAYERS = (5520, 41280, 485568, 5218560, 57048840, 619174704, 6614267016,
          66027701124, 449491646892, 563400143844, 6617546556, 96)


def compose(p, q):
    return q.translate(p + bytes(196))


def partition(p):
    # Canonical names by first occurrence across all 24 centre sites.
    names = {}
    return bytes(names.setdefault(x, len(names)) for x in compose(initial, p)[36:])


def words(bound, p=ID, last=-1):
    yield p, bound
    if bound:
        for m, step in enumerate(MOVES):
            if m % 8 != last:  # consecutive turns of one face shorten
                yield from words(bound - 1, compose(p, step), m % 8)


def action(p):
    # A-centre relabelling and the ordered preimages of each A-edge triple,
    # ignoring cyclic shifts of the three output labels. This determines
    # the projected AE of p x for EVERY full labelled x.
    key = [initial[p[i]] for i in CENTRES]
    for triple in EDGES:
        i, j, k = (p.index(e) for e in triple)
        key.extend(min((i, j, k), (j, k, i), (k, i, j)))
    return bytes(key)


def census():
    # p = u v^-1 preserves centre triples iff u and v give the same partition.
    # Every shortest p of length <=9 has such a split with these two bounds.
    prefixes = defaultdict(list)
    for u, rem in words(4):
        prefixes[partition(u)].append((u, 4 - rem))
    costs = {}
    for v, rem in words(5):
        hits = prefixes.get(partition(v))
        if hits:
            inv = bytes(map(v.index, ID))
            for u, d in hits:
                p = compose(u, inv)
                assert partition(p) == partition(ID)
                costs[p] = min(costs.get(p, 10), d + 5 - rem)
    # A simultaneous rotation of output labels preserves entrance distance
    # because T contains every frame. The union bound needs one cheapest
    # representative for each resulting key.
    best = {}
    for p, d in costs.items():
        key = min(action(compose(r, p)) for r in FRAMES)
        best[key] = min(best.get(key, 10), d)
    hist = Counter(best.values())
    counts = [hist[i] for i in range(10)]
    assert counts == [1, 0, 0, 0, 0, 0, 60, 36, 606, 547]
    print("prefix actions by minimum cost", counts)
    # Skip identity. In the preimage of one AE projection there are 81
    # full edge arrangements, even when p mixes the projected edge triples.
    extra = sum(hist[d]*sum(LAYERS[:10-d]) for d in range(1, 10))
    print("additional (A centres, full edges) at most", extra*81)
    return extra*81


def residual(path, capacity):
    # Each row represents an edge orbit. Each of its 81 lifts determines
    # the opposite orbit. At fixed full edges all A and B choices pair freely.
    weights, sizes, links, last = [], [], [], []
    with open(path, 'rb') as f:
        def read(n):
            a = array('I')
            a.fromfile(f, n)
            if sys.byteorder == 'big':
                a.byteswap()
            return a
        orbit_count = read(1)[0]
        assert orbit_count == 10568
        for _ in range(orbit_count):
            size, n = read(2)
            sizes.append(size)
            row = read(2*n)
            weights.append(sum(row[1::2]))
            last.append(row[1] if n and row[0] == 0 else 0)
            links.append(read(81))
        assert not f.read(1)
    assert sum(sizes) == 2956800
    assert sum(s*k for s,k in zip(sizes,last)) == 96
    mixed = sum(960*s*k*sum(weights[j]-last[j] for j in adj)
                for s,k,adj in zip(sizes,last,links))
    print("depths 11 and 10 in that order", mixed)
    assert mixed == 20576747520
    # Frequency of each possible number of opposite-side completions
    # per (A centres, full edges) record with A depth >=10.
    freq = Counter()
    for w, size, adj in zip(weights, sizes, links):
        for j in adj:
            freq[weights[j]] += size*w
    assert sum(freq.values()) == 81*sum(LAYERS[10:])
    total = 960*sum(k*n for k, n in freq.items())
    assert total == 1155720372584474880
    # Grant the new entrances first choice of the most valuable records.
    saved = 0
    for k in sorted(freq, reverse=True):
        take = min(freq[k], capacity)
        saved += 960*k*take
        capacity -= take
    # By checkerboard exchange the same maximum applies on the other side.
    print("both depths >=10", total)
    print("rescued per side at most", saved)
    print("outside these entrances at least", total-2*saved)
    assert total-2*saved == 903277422530991360


if __name__ == '__main__':
    assert len(FRAMES) == 12 and sorted(sum(EDGES, ())) == list(range(24, 36))
    assert sum(LAYERS) == 369600*2956800
    assert all(compose(m, MOVES[i ^ 8]) == ID for i, m in enumerate(MOVES))
    assert all(partition(r) == partition(ID) for r in FRAMES)
    assert all(action(MOVES[f]) == action(ID) for f in A)
    capacity = census()
    if len(sys.argv) > 1:
        residual(sys.argv[1], capacity)
