"""Exact incidence-capacity cuts for a fixed checkerboard sector.

Each side partitions GM targets into M slices of G positions. An entry d[i,j]
counts their physical intersection. Capacities a[i], b[j] upper-bound the
number covered by each slice's catalogue. Optional extra is an edge-wide
upper bound for other catalogues. This is a bound on catalogue coverage only.
"""
from collections import Counter, deque
from random import Random


class Flow:
    def __init__(self, n):
        self.graph = [[] for _ in range(n)]

    def add(self, u, v, cap):
        if cap < 0:
            raise ValueError("negative capacity")
        self.graph[u].append([v, cap, len(self.graph[v])])
        self.graph[v].append([u, 0, len(self.graph[u])-1])

    def solve(self, source, sink):
        total = 0
        while True:
            level = [-1]*len(self.graph)
            level[source] = 0
            q = deque([source])
            while q:
                u = q.popleft()
                for v, cap, _ in self.graph[u]:
                    if cap and level[v] < 0:
                        level[v] = level[u]+1
                        q.append(v)
            if level[sink] < 0:
                return total, {i for i, d in enumerate(level) if d >= 0}
            cur = [0]*len(level)

            def send(u, limit):
                if u == sink:
                    return limit
                while cur[u] < len(self.graph[u]):
                    e = self.graph[u][cur[u]]
                    v, cap, rev = e
                    if cap and level[v] == level[u]+1:
                        pushed = send(v, min(limit, cap))
                        if pushed:
                            e[1] -= pushed
                            self.graph[v][rev][1] += pushed
                            return pushed
                    cur[u] += 1
                return 0

            while amount := send(source, sum(e[1] for e in self.graph[source])):
                total += amount


def verify_cut(g, m, a, b, intersections, x, y, extra=0):
    """Check a proposed cut independently of the flow implementation.

    The caller must establish that intersections are the physical incidence
    counts and that a,b,extra upper-bound their respective catalogues.
    """
    if g <= 0 or m <= 0 or extra < 0 or len(a) > m or len(b) > m:
        raise ValueError("invalid sector")
    if any(not 0 <= v <= g for v in (*a.values(), *b.values())):
        raise ValueError("invalid capacity")
    if not set(x) <= a.keys() or not set(y) <= b.keys():
        raise ValueError("excluded owner not supplied")
    overlap = sum(d for (i,j),d in intersections.items() if i in x and j in y)
    if overlap < 0:
        raise ValueError("negative intersection")
    return max(0, g*m - sum(g for _ in x) - sum(g for _ in y) + overlap
               - sum(v for i,v in a.items() if i not in x)
               - sum(v for j,v in b.items() if j not in y) - extra)


def exact_cut(g, m, a, b, positive_intersections, extra=0):
    """Best rectangular cut over all S x T, with sparse positive capacities.

    a,b map occupied slice IDs to capacities; missing entries have zero
    capacity. Intersections need only include pairs with both capacities
    positive. Caller supplies the exact d[i,j] for those pairs.
    """
    if g <= 0 or m <= 0 or extra < 0 or any(
            not 0 < v <= g for v in list(a.values())+list(b.values())):
        raise ValueError("invalid capacity")
    edges = [(i,j,d) for (i,j),d in positive_intersections.items() if d]
    if any(i not in a or j not in b or not 0 < d <= g for i,j,d in edges):
        raise ValueError("invalid intersection")
    row_sum, col_sum = Counter(), Counter()
    for i,j,d in edges:
        row_sum[i] += d
        col_sum[j] += d
    if any(v > g for v in row_sum.values()) or any(v > g for v in col_sum.values()):
        raise ValueError("intersection exceeds slice size")
    # Optimize complements X=not S, Y=not T. A zero-capacity
    # vertex need never be excluded: its cost G exceeds its possible gain.
    # Maximize sum_{X,Y} d - sum_X(G-a) - sum_Y(G-b).
    ai = {i:2+k for k,i in enumerate(sorted(a))}
    bi = {j:2+len(ai)+k for k,j in enumerate(sorted(b))}
    first = 2+len(ai)+len(bi)
    f = Flow(first+len(edges))
    inf = 1+sum(d for _,_,d in edges)+sum(g-v for v in a.values())+sum(g-v for v in b.values())
    for i,v in a.items():
        f.add(ai[i],1,g-v)
    for j,v in b.items():
        f.add(bi[j],1,g-v)
    for k,(i,j,d) in enumerate(edges,first):
        f.add(0,k,d)
        f.add(k,ai[i],inf)
        f.add(k,bi[j],inf)
    cut, reachable = f.solve(0,1)
    x = {i for i,k in ai.items() if k in reachable}
    y = {j for j,k in bi.items() if k in reachable}
    gain = sum(d for i,j,d in edges if i in x and j in y) - sum(g-a[i] for i in x) - sum(g-b[j] for j in y)
    if gain != sum(d for _,_,d in edges)-cut:
        raise AssertionError("cut certificate mismatch")
    baseline = g*m-sum(a.values())-sum(b.values())-extra
    holes = verify_cut(g,m,a,b,positive_intersections,x,y,extra)
    if holes != max(0,baseline+gain):
        raise AssertionError("independent certificate mismatch")
    return dict(holes_lower=holes, baseline=baseline,
                gain=gain, excluded_A=sorted(x), excluded_B=sorted(y))


def self_test(trials=1000):
    rng = Random(230033)
    for _ in range(trials):
        m = rng.randrange(1,7)
        g = rng.randrange(1,10)
        # Sum of G permutation matrices gives a G-regular incidence table.
        d = {}
        for _ in range(g):
            perm = list(range(m))
            rng.shuffle(perm)
            for i,j in enumerate(perm):
                d[i,j] = d.get((i,j),0)+1
        aa = [rng.randrange(g+1) for _ in range(m)]
        bb = [rng.randrange(g+1) for _ in range(m)]
        a = {i:v for i,v in enumerate(aa) if v}
        b = {i:v for i,v in enumerate(bb) if v}
        dd = {(i,j):v for (i,j),v in d.items() if i in a and j in b}
        got = exact_cut(g,m,a,b,dd)["holes_lower"]
        best = 0
        for s in range(1<<m):
            ca = sum(aa[i] for i in range(m) if s>>i&1)
            for t in range(1<<m):
                cb = sum(bb[j] for j in range(m) if t>>j&1)
                joint = sum(v for (i,j),v in d.items() if s>>i&1 and t>>j&1)
                best = max(best,joint-ca-cb)
        if got != best:
            raise AssertionError((g,m,got,best))
    return trials


if __name__ == "__main__":
    print("Passed",self_test(),"exhaustive rectangular-cut controls")
