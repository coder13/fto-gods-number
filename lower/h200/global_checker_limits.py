"""Full-space limits for one retained checkerboard route per key."""
from collections import Counter
from functools import cached_property
from itertools import accumulate, combinations, permutations, product
from math import factorial, prod
import json

from global_checker_cells import TOTAL, HIST, histogram
from global_checker_cross import A, B, G, generated, inverse, times
from model import moves, rotations, parity, require

EDGES = factorial(12)//2
CENTRES = factorial(12)//(factorial(3)**4)
BITS = ('AA','AB','BA','BB')
FIRST = (0,1,2,3,4,6)


def edge(p):
    return bytes(j-24 for j in p[24:36])


def partitions(indices):
    if not indices:
        yield ()
        return
    for y,z in combinations(indices[1:],2):
        rest = tuple(x for x in indices[1:] if x not in (y,z))
        for p in partitions(rest):
            yield ((indices[0],y,z),)+p


def cycles(p):
    out = []
    todo = set(p)
    while todo:
        i = min(todo)
        orbit = []
        while i in todo:
            todo.remove(i)
            orbit.append(i)
            i = p[i]
        out.append(tuple(sorted(orbit)))
    return tuple(out)


def profile(group):
    return Counter(tuple(sorted(map(len,cycles(p)))) for p in group)


def burnside(left,right):
    # A matching cycle type has an odd centralizer element (exchange
    # equal odd cycles). Exactly half the conjugators are even.
    c,d = profile(left),profile(right)
    total = 0
    for key,n in c.items():
        parts = Counter(key)
        require(any(k%2 and m>1 for k,m in parts.items()),'odd centralizer')
        total += n*d[key]*prod(k**m*factorial(m) for k,m in parts.items())//2
    q,r = divmod(total,len(left)*len(right))
    require(not r,'Burnside residue')
    return q


def stabilizers(right):
    # Count right elements supported on any subcollection of disjoint
    # 3-cycles. Complete the fixed points into arbitrary remaining triples.
    hist = Counter()
    for r in right:
        c = cycles(r)
        if all(len(t) in (1,3) for t in c):
            moved = tuple(t for t in c if len(t)==3)
            for more in partitions(tuple(t[0] for t in c if len(t)==1)):
                hist[tuple(sorted(moved+more))] += 1
    return hist


def trits(p):
    u = bytes(range(12))
    out = [u]
    for a,b,c in p:
        v = bytearray(u)
        v[a],v[b],v[c] = b,c,a
        turn = bytes(v)
        square = times(turn,turn)
        out += [times(q,r) for q in out for r in (turn,square)]
    return out


def compatible_count(ps,masks):
    # Each bit denotes a candidate second partition. Two partitions
    # are compatible iff no pair of slots shares a triple in both.
    conflicts = {(a,b):0 for a,b in combinations(range(12),2)}
    types = [0]*4
    for i,(p,m) in enumerate(zip(ps,masks)):
        bit = 1<<i
        types[m] |= bit
        for t in p:
            for pair in combinations(t,2):
                conflicts[pair] |= bit
    out = [0]*16
    for p,m in zip(ps,masks):
        bad = 0
        for t in p:
            for pair in combinations(t,2):
                bad |= conflicts[pair]
        matched = 0
        for j,pool in enumerate(types):
            n = (pool & ~bad).bit_count()
            out[m | (j<<2)] += n
            matched += n
        require(matched==6**4,'number of compatible partitions')
    return out


def image(p,z):
    return tuple(sorted(tuple(sorted(z[i] for i in t)) for t in p))


class Router:
    """Give a shortest setup to an unambiguous edge alignment in the selected orders."""
    def __init__(self):
        self.patterns = []
        self.faces = {}
        for fs in (A,B):
            gens = [edge(moves[f]) for f in fs]
            self.patterns.append(tuple(tuple(i for i,x in enumerate(s) if i!=x) for s in gens))
            for t in self.patterns[-1]:
                self.faces[sum(1<<i for i in t)] = len(self.patterns)-1
        self.shifts = [edge(m) for m in moves]

    @cached_property
    def bad(self):
        """Optional bulk index. A single setup lookup needs only the eight faces."""
        return [{p for p in partitions(tuple(range(12))) if set(p)&set(t)} for t in self.patterns]

    def mask(self,e):
        """Bit 2*x+y is set if e maps a whole y face onto an x face."""
        mask = 0
        for y,ts in enumerate(self.patterns):
            for a,b,c in ts:
                x = self.faces.get((1<<e[a]) | (1<<e[b]) | (1<<e[c]))
                if x is not None:
                    mask |= 1<<(2*x+y)
        return mask

    def first(self,e,all_orders=False):
        """Return one shortest setup. FIRST is six alternatives, not a six-turn setup."""
        require(len(e)==12 and set(e)==set(range(12)) and not parity(e),'even edges required')
        allowed = 15 if all_orders else 6
        def pick(v):
            bits = allowed & ~self.mask(v)
            return BITS[(bits & -bits).bit_length()-1] if bits else None
        direct = pick(e)
        if direct:
            return (),direct
        for i in (FIRST[:1] if all_orders else FIRST):
            order = pick(times(e,self.shifts[i]))
            if order:
                return (i,),order
        order = pick(times(times(e,self.shifts[0]),self.shifts[1]))
        require(not all_orders and order is not None,'escape certificate')
        return (0,1),order

    def setups(self,e,orders=('AB','BA')):
        """Input is a 12-byte edge row on 0..11. Output contains all shortest choices."""
        require(len(e)==12 and set(e)==set(range(12)) and not parity(e),'even edges required')
        requested = [BITS.index(o) for o in orders]
        require(requested,'no order')
        for n in range(3):
            out = []
            for path in product(range(16),repeat=n):
                v = e
                for m in path:
                    v = times(v,self.shifts[m])
                mask = self.mask(v)
                for k in requested:
                    if not (mask>>k&1):
                        out.append((path,BITS[k]))
            if out:
                return out
        raise ValueError('setup bound violated')


def escape(ps,masks,misses,rows,cols,direct):
    # P is the pullback of the first trit partition through the current
    # edge row. A physical move takes both P and Q to their pullbacks.
    shifts = [inverse(edge(m)) for m in moves]
    def erosion(bad):
        degree = Counter()
        stuck = set()
        for p in bad:
            n = sum(image(p,z) not in bad for z in shifts)
            degree[n] += 1
            if not n:
                stuck.add(p)
        return stuck,degree

    peeled = []
    hist = []
    for flag,own in [(1,rows),(2,cols),(3,None)]:
        bad = {p for p,m in zip(ps,masks) if m&flag==flag}
        stuck,counts = erosion(bad)
        require(stuck==({tuple(sorted(own))} if own else set()),'unexpected core')
        require(not erosion(stuck)[0],'third turn needed')
        peeled.append(stuck)
        hist.append({str(k):v for k,v in sorted(counts.items())})
    require(hist[0]==hist[1],'escape counts')
    # Since failure for a pair is a conjunction, universal quantification
    # over one common move distributes over the two single tests.
    next_masks = [int(p in peeled[0])+2*int(p in peeled[1]) for p in ps]
    counts = compatible_count(ps,next_masks)
    require(sum(n for i,n in enumerate(counts) if i&6==6)==1,'only one opposite pair')
    if direct:
        # Independent of bitwise incidence. Count compatible pairs among
        # the exceptional partitions by comparing twelve intersection cells.
        def conflict(p):
            return sum(1<<(12*i+j) for t in p for i,j in combinations(t,2))
        bad = [[conflict(p) for p,m in zip(ps,masks) if m&k==k] for k in (1,2,3)]
        for name,x,y in [('AB or BA',bad[1],bad[0]),('any order',bad[2],bad[2])]:
            n = sum(not (a&b) for a in x for b in y)
            require(n*12==misses[name]['oriented_edges'],'sparse intersection')
    for label,mask in [('AB',2),('AB or BA',6),('any order',15)]:
        outside = misses[label]['oriented_edges']
        hard = 12*sum(n for i,n in enumerate(counts) if i&mask==mask)
        if mask==15:
            require(not peeled[2] and hard==0,'both orders')
        n = [EDGES-outside,outside-hard,hard]
        require(all(k>=0 and k%12==0 for k in n),'distance totals')
        misses[label]['oriented_edges_by_setup_cost'] = n
        misses[label]['positions_by_setup_cost'] = [k//12*CENTRES**2*G for k in n]
        require(sum(misses[label]['positions_by_setup_cost'])==TOTAL,'setup census')
    return dict(one_end=hist[0],either_end=hist[2])


def geometry(direct=False):
    groups = [[edge(moves[f]) for f in fs] for fs in (A,B)]
    left = [generated(t) for t in groups]
    right = [generated(t+list(map(edge,rotations))) for t in groups]
    require(all(len(g)==81 for g in left) and all(len(g)==972 for g in right),
            'edge actions')
    require(all(not parity(p) for g in right for p in g),'right parity')
    # The two partitions label a 4x4 grid with a missing diagonal.
    rows,cols = [tuple(tuple(i for i,x in enumerate(s) if x!=i) for s in t) for t in groups]
    for p,g in zip([rows,cols],left):
        require(set(trits(p))==set(g),'left trit supports')
    require(all(len(set(a)&set(b))<=1 for a in rows for b in cols),'transversals')
    cols = [next(b for b in cols if not set(a)&set(b)) for a in rows]
    grid = {(i,j):next(iter(set(a)&set(b))) for i,a in enumerate(rows)
            for j,b in enumerate(cols) if i!=j}
    even = 0
    for h in permutations(range(4)):
        z = bytearray(12)
        for (i,j),k in grid.items():
            z[k] = grid[h[i],h[j]]
        even += not parity(z)
    require(even==12,'joint edge stabilizer')

    ps = list(partitions(tuple(range(12))))
    require(len(set(ps))==len(ps)==15400,'partitions')
    tables = [stabilizers(g) for g in right]
    indexed = [set(g) for g in right]
    masks = []
    for p in ps:
        if direct:
            local = set(trits(p))
            require(all(len(local & g)==t[p] for g,t in zip(indexed,tables)),
                    'independent stabilizer mismatch')
        masks.append(sum((t[p]>1)<<i for i,t in enumerate(tables)))
        require(masks[-1]==int(bool(set(p)&set(rows)))+2*int(bool(set(p)&set(cols))),
                'whole-face criterion')
    counts = compatible_count(ps,masks)
    require(sum(counts)*even==EDGES,'edge count')
    sizes = []
    for t in tables:
        require(len(t)==len(ps) and all(t[p] in (1,3,9,27,81) for p in ps),'bad stabilizer')
        hist = Counter(t[p] for p in ps)
        orbits = {}
        for h,n in sorted(hist.items()):
            q,r = divmod(n*even*6**4*h,81*972)
            require(not r,'nonintegral orbit count')
            orbits[h] = q
        sizes.append(orbits)
    classes = sum(sizes[0].values())
    require(sizes[0]==sizes[1] and
            all(burnside(x,y)==classes for x,y in product(left,right)),'orbit mismatch')
    free = sizes[0][1]*81*972
    for i in range(4):
        require(sum(n*even for m,n in enumerate(counts) if not (m>>i&1))==free,'free edges')
    misses = {}
    for name,mask in [('AB',2),('AB or BA',6),('any order',15)]:
        edges = sum(n*even for m,n in enumerate(counts) if m&mask==mask)
        require(edges*TOTAL%EDGES==0,'frame quotient')
        misses[name] = dict(oriented_edges=edges,positions=edges*TOTAL//EDGES)
    exits = escape(ps,masks,misses,rows,cols,direct)
    return dict(classes=classes,classes_by_stabilizer={str(k):v for k,v in sizes[0].items()},
                ties_in_bit_order=list(BITS),oriented_edges_by_mask=[x*even for x in counts],
                outside_free_alignments=misses,one_step_choices_for_tied_partitions=exits)


def middles(start,end):
    # First and final blocks must be singletons. An interior block
    # may be a commuting pair. Count directly with the move tables.
    partner = {}
    for f in range(8):
        partner[f], = [i for i in range(8) if i!=f and
                       times(moves[f],moves[i])==times(moves[i],moves[f])]
    require(all((f in A)!=(g in A) for f,g in partner.items()),'axis colouring')
    result = [1]+[0]*23
    # First turn is outside the starting class. Last is outside the end class.
    dp = [Counter() for _ in result]
    for f in range(8):
        if f not in start:
            dp[1][f,1] = 2
    for d in range(1,len(dp)):
        for (last,width),n in dp[d].items():
            if width==1 and last not in end:
                result[d]+=n
            for f in range(8):
                if f==last or f==partner[last]:
                    continue
                if d+1<len(dp):
                    dp[d+1][f,1]+=2*n
                if f<partner[f] and d+2<len(dp):
                    dp[d+2][f,2]+=4*n
    check = [1,8 if start==end else 0,48,576]
    for _ in range(4,24):
        check.append(12*(check[-1]+check[-2]))
    require(check==result,'axis recurrence')
    return result


def volume(pool,limit):
    # Dual price. Even taking all excess above the cutoff, the
    # contribution from any choice of at most limit items is bounded.
    room = limit
    total = 0
    for p,n in sorted(pool.items(),reverse=True):
        take = min(n,room)
        total += take*p
        room -= take
        if not room:
            break
    excess = sum(n*max(0,w-p) for w,n in pool.items())
    require(room==0 and total==limit*p+excess,'dual mismatch')
    return dict(limit=limit,cutoff=p,excess=excess,ceiling=total)


def threshold(pool):
    need = TOTAL
    used = 0
    for p,n in sorted(pool.items(),reverse=True):
        if p==0:
            break
        count = min(n,(need+p-1)//p)
        need -= count*p
        used += count
        if need<=0:
            break
    require(need<=0,'pool insufficient')
    prior = volume(pool,used-1)
    require(prior['ceiling']<TOTAL<=volume(pool,used)['ceiling'],'threshold')
    return dict(necessary=used,one_fewer=prior)


def summary(direct=False):
    geo = geometry(direct)
    rows = {}
    for fs in (A,B):
        rows[fs] = Counter(map(tuple,histogram(fs)))
    require(rows[A]==rows[B],'different left costs')
    ball = list(accumulate(HIST))
    perms = {(a,b):middles(a,b) for a,b in product((A,B),repeat=2)}
    results = {}
    for code,orders in [('AB',[(A,B)]),('AB or BA',[(A,B),(B,A)]),('any order',list(perms))]:
        pool,whole = Counter(),Counter()
        for d in range(24):
            count = sum(perms[p][d] for p in orders)
            if not count:
                continue
            costs = [ball[min(11,23-d-i)] if i+d<=23 else 0 for i in range(12)]
            w = sum(cost*v for cost,v in zip(costs,HIST))
            whole[w] += count
            check = 0
            for row,n in rows[A].items():
                v = sum(x*y for x,y in zip(row,costs))
                pool[v] += count*n
                check += n*v
            require(w==check,'width')
        keys = len(orders)*geo['classes']*CENTRES**2
        results[code] = dict(one_per_key=volume(pool,keys),occurrences=threshold(pool),
                             middles=threshold(whole))
    return dict(universe=TOTAL,geometry=geo,limits=results)


if __name__=='__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--direct',action='store_true',help='also intersect all 15,400 trit subgroups')
    print(json.dumps(summary(p.parse_args().direct),indent=2))
