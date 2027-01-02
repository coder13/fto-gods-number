"""Lower bound on coverage from first and separated second checkerboard entries."""
from collections import Counter, defaultdict
from hashlib import sha256
from heapq import heappop, heappush
from itertools import accumulate
import json
from pathlib import Path

from global_checker_cells import HIST, ROOT, TOTAL, CORNERS, read, histogram, transitions
from global_checker_cross import A
from global_checker_route import B_SITES, factor
from model import require, solved, step

BALL = list(accumulate(HIST))
N = BALL[-1]
PROFILE = ROOT/'global-checker-profile.txt'
ARRIVALS = ROOT/'global-checker-arrivals.txt'


def profile(path=PROFILE):
    caps = {}
    pairs = {}
    lines = path.read_text().splitlines()
    require(lines[:2]==['group '+str(i)+' '+' '.join(map(str,HIST)) for i in range(2)]
            and lines[2:4]==['classes 39464','direct 12 per_case 933120'],'profile audit')
    for s in lines[4:]:
        tag,k,i,*row = s.split()
        data = tuple(map(int,row))
        k,i = int(k),int(i)
        if tag=='cap':
            require(len(data)==12 and (k,i) not in caps,'profile row')
            caps[k,i] = data
        else:
            require(tag=='pair' and len(data)==1 and (k,i) not in pairs,'pair')
            pairs[k,i] = data[0]
    ref = {(int(i),int(j)):int(n) for line in (ROOT/'global-checker-pairs.txt').read_text().splitlines()
           if line.startswith('pair ') for _,i,j,n,*_ in [line.split()]}
    require(pairs==ref and len(caps)==132,'pair crosscheck')
    for k in range(1,12):
        for i in range(12):
            for j,v in enumerate(caps[k,i]):
                require(max(0,BALL[i]+BALL[j]-N)<=v<=min(BALL[i],BALL[j])
                        and v==caps[k,j][i] and (k==1 or v<=caps[k-1,i][j])
                        and (j==0 or v>=caps[k,i][j-1]),'impossible overlap')
    return caps


def credits(caps,selective):
    # A price per occurrence must work even if we do not know which
    # first trit on the second occurrence aligns with this first trit.
    def value(n):
        return max(0,10*n-N) if selective else n
    result = [[value(b) for b in BALL]]
    for k in range(1,12):
        def both(i,j):
            return value(BALL[i]+BALL[j]-caps[k,i][j])
        pay = [both(i,i)//2 for i in range(12)]
        # Enforce every mixed-radius constraint, favouring larger radii.
        for i in reversed(range(12)):
            pay[i] = min(pay[i],*(both(i,j)-pay[j] for j in range(i+1,12)),both(i,0))
        require(all(x>=0 for x in pay) and all(pay[i]+pay[j]<=both(i,j)
                for i in range(12) for j in range(12)),'invalid pair prices')
        result.append(pay)
    return result


def dual(rows,demand):
    """Optimize an integer transportation problem on the 13 possible uses.

    Each item starts unused. Reassign items along a cheapest residual
    path from unused to an unfilled column. Potentials at termination
    give a small certificate that does not depend on this optimizer.
    """
    costs = sorted(rows)
    n = len(demand)
    require(sum(rows.values())==sum(demand) and min(demand)>=0 and
            all(len(r)==n and r[0]==0 for r in costs),'supply mismatch')
    allocation = [[0]*n for _ in costs]
    heaps = [[[] for _ in demand] for _ in demand]
    def add(i,a,count):
        if not allocation[i][a]:
            for b in range(n):
                if a!=b:
                    heappush(heaps[a][b],(costs[i][b]-costs[i][a],i))
        allocation[i][a]+=count
    for i,r in enumerate(costs):
        add(i,0,rows[r])

    def shortest(final):
        edges = []
        for a in range(n):
            for b in range(n):
                h = heaps[a][b]
                while h and not allocation[h[0][1]][a]:
                    heappop(h)
                if h:
                    edges.append((a,b,*h[0]))
        dist = [0]*n if final else [0]+[10**30]*(n-1)
        parent = [None]*n
        for _ in range(n):
            changed = False
            for a,b,w,i in edges:
                if dist[b]>dist[a]+w:
                    parent[b]=(i,a)
                    dist[b]=dist[a]+w
                    changed = True
            if not changed:
                return dist,parent
        raise ValueError('negative residual cycle')

    for target in range(1,n):
        left = demand[target]
        while left:
            _,parent = shortest(False)
            b = target
            path = []
            amount = left
            while b:
                require(parent[b] is not None and len(path)<n,'disconnected allocation')
                i,a = parent[b]
                path.append((i,a,b))
                amount = min(amount,allocation[i][a])
                b = a
            require(amount>0,'zero flow')
            for i,a,b in path:
                allocation[i][a]-=amount
                add(i,b,amount)
            left-=amount
    pot,_ = shortest(True)
    price = [x-pot[0] for x in pot]
    require([sum(row) for row in allocation]==[rows[r] for r in costs] and
            list(map(sum,zip(*allocation)))==demand,'allocation check')
    primal = sum(n*v for vals,row in zip(allocation,costs) for n,v in zip(vals,row))
    require(primal==verify(rows,demand,price)[1],'duality gap')
    return price


def verify(rows,demand,prices):
    require(prices[0]==0 and len(prices)==len(demand),'price vector')
    loss = sum(n*max(p-w for p,w in zip(prices,row)) for row,n in rows.items())
    return loss,sum(n*p for n,p in zip(demand,prices))-loss


def bundles(hist):
    """Form all twelve left translates explicitly, in the corner histogram's order."""
    core,arcs = factor([i for a in A for i in (a,a+8)],set(range(24))|set(B_SITES))
    require(arcs==transitions(range(24),A) and len(hist)==len(core)==CORNERS,'core order')
    def labels(p):
        return bytes(solved[p[i]] for i in B_SITES)
    def shape(row):
        seen = {}
        return bytes(seen.setdefault(i,len(seen)) for i in row)
    by = defaultdict(list)
    for i,p in enumerate(core):
        by[shape(labels(p))].append(i)
    require(len(by)==960 and len(set(map(labels,core)))==CORNERS,'colour action')
    gamma = by[shape(labels(core[0]))]
    require(len(gamma)==12,'relabel subgroup')
    rows = Counter()
    for cs in by.values():
        require({step(core[g],core[cs[0]]) for g in gamma}=={core[i] for i in cs},
                'incomplete left coset')
        rows[tuple(map(sum,zip(*(hist[i] for i in cs))))]+=1
    return rows


def transport(left,d,count,hits,rates):
    width,remainder = divmod(CORNERS,sum(left.values()))
    need = [0,hits[0]]+[2*x for x in hits[1:]]
    require(len(hits)==len(rates) and all(len(row)==12 for row in rates),'rate shape')
    need[0] = count*CORNERS-sum(need)
    require(not remainder and width in (1,12) and need[0]>=0 and
            all(x%width==0 for x in hits),'insufficient or unbundled occurrences')
    need = [n//width for n in need]
    rows = Counter()
    for freq,n in left.items():
        costs = [0]+[sum(q*rate[min(11,23-d-i)] for i,q in enumerate(freq)) for rate in rates]
        rows[tuple(costs)]+=n*count
    if not count:
        require(not any(need),'empty demand')
        return dict(demand=need,prices=[0]*len(need),loss=0,guarantee=0)
    price = dual(rows,need)
    loss,paid = verify(rows,need,price)
    return dict(demand=need,prices=price,loss=loss,guarantee=paid)


def analyze(path=ARRIVALS):
    raw = path.read_bytes()
    lines = raw.decode().splitlines()
    records = [list(map(int,s.split()[1:])) for s in lines if s.startswith('arrival ')]
    require(len(records) in (5,8,9),'depth')
    name = {5:'four',8:'seven',9:'eight'}[len(records)]
    meta,ref = read(ROOT/f'global-checker-{name}.txt')
    header = (ROOT/f'global-checker-{name}.txt').read_text().splitlines()
    require(len(lines)==len(records)+5 and lines[:4]==header[:2]+header[3:5],'report header')
    t = lines[-1].split()
    require(t[::2]==['groups','controls','keys'] and int(t[1])==meta['blocks']
            and int(t[3])>0 and int(t[5])>0,'missing final controls')
    prior = json.loads((ROOT/'global-checker-cross.json').read_text())
    caps = profile()
    simple,net = [credits(caps,b) for b in [False,True]]
    hist = histogram(A)
    separate = Counter(map(tuple,hist))
    left = bundles(hist)
    value = total = keys = paired = 0
    old_pair = new_single = full = 0
    report = []
    for (i,base,count,*hits), (d,n,k,*rest), prev in zip(records,ref,prior['levels']):
        require((i,base)==(d,n) and len(hits)==12 and min(hits)>=0 and sum(hits)==k
                and base<=count and rest[-1]==prev['one_side'],'different keys')
        plain = transport(left,d,count,hits,simple)
        selective = transport(left,d,count,hits,net)
        unbundled = transport(separate,d,count,hits,net)
        single = transport(left,d,n,[k]+[0]*11,net)
        blocks = transport(left,d,n,[k],[[0]*11+[1]])
        full+=blocks['guarantee']
        old_pair+=unbundled['guarantee']
        new_single+=single['guarantee']
        require(selective['guarantee']>=unbundled['guarantee'],'weaker bundle')
        total+=plain['guarantee']
        value+=max(single['guarantee'],selective['guarantee'])
        keys+=k
        paired+=sum(hits[1:])
        moment = prev['second_moment_numerator']
        def combine(v):
            return -((4*moment-CORNERS*v)//(5*CORNERS))
        bound = combine(value)
        require(0<=bound<=TOTAL and total<=prev['unrestricted_hull'],'invalid population')
        report.append(dict(depth=d,keys=k,normalized_middles=n,arrivals=count,
                           single_keys=hits[0],pairs_by_distance=hits[1:],
                           plain=plain,selective=selective,single=single,unbundled=unbundled,
                           blocks=blocks,one_side=total,combined=bound))
    return dict(arrivals_sha256=sha256(raw).hexdigest(),keys_sha256=meta['sha256'],
                profile_sha256=sha256(PROFILE.read_bytes()).hexdigest(),
                levels=report,total_keys=keys,paired_keys=paired,one_side=total,
                distinct_bundle_profiles=len(left),full_blocks_at_least=full,
                original=prev['union_at_least'],pair_only=combine(old_pair),
                bundle_only=combine(new_single),net=value,positions_at_least=bound,
                improvement=bound-prev['union_at_least'],
                outside_at_most=TOTAL-bound,percent_at_least=100*bound/TOTAL)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',type=Path,nargs='?',default=ARRIVALS)
    print(json.dumps(analyze(parser.parse_args().path),indent=2))
