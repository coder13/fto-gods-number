"""Audit a deterministic overlap cap for opposite checkerboard finishes."""
from hashlib import sha256
from itertools import accumulate
import json

from global_checker_cells import ROOT, TOTAL, CORNERS, HIST, histogram, read
from model import group_actions, identity, moves, require, rotations, solved, step

A = (0,1,2,5)
B = (3,4,6,7)
G = CORNERS
FACTORS = (5,6,8,9,10,15,18,24,30,40,45)


def inverse(p):
    return bytes(p.index(i) for i in range(len(p)))


def times(p,q):
    return q.translate(p+bytes(256-len(p)))


def generated(gens):
    rows = [bytes(range(len(gens[0])))]
    seen = set(rows)
    for x in rows:
        for g in gens:
            y = times(x,g)
            if y not in seen:
                rows.append(y)
                seen.add(y)
    return rows


def swap_check():
    # An actual solved-fixing action interchanges the two face classes
    # while preserving the free rotations and every path length.
    for p,c in group_actions():
        if step(c,step(solved,p)) != solved:
            continue
        back = inverse(p)
        turns = [moves.index(times(back,times(m,p))) for m in moves]
        if {turns[i]%8 for i in A} != set(B):
            continue
        require({turns[i]%8 for i in B} == set(A) and sorted(turns)==list(range(16)),
                'face class swap')
        require({times(back,times(r,p)) for r in rotations} == set(rotations),
                'swap does not preserve frames')
        return turns
    raise ValueError('no swap')


def verify_spectrum(reps,sizes,kernel,matrix):
    # Rebuild conjugacy orbits using the full corner slots and the OTHER
    # four faces. The C++ enumeration uses 12 opposite centre sites.
    gens = [moves[m][:24] for m in B]
    group = generated(gens)
    require(len(group)==G and reps[0]==identity[:24] and len(reps)==len(sizes),
            'group or representatives')
    cl = {}
    for k,r in enumerate(reps):
        require(r not in cl,'repeated class')
        q = [r]
        cl[r]=k
        for x in q:
            for g in gens:
                y = times(inverse(g),times(x,g))
                if y not in cl:
                    q.append(y)
                    cl[y]=k
                require(cl[y]==k,'class intersection')
        require(len(q)==sizes[k] and G%sizes[k]==0,'class size')
    require(set(cl)==set(group),'missing elements')
    # For a fixed c, v^-1 u v = u c is possible iff u and u c are
    # conjugate. Each success contributes the centralizer order of u.
    counts = [sum(G//sizes[cl[u]] for u in group if cl[u]==cl[times(u,c)]) for c in reps]
    require(counts==kernel and sum(a*b for a,b in zip(sizes,counts))==G**2,'kernel counts')
    for u in group:
        require(kernel[cl[u]]==kernel[cl[inverse(u)]],'asymmetric kernel')
    require(len(matrix)==len(reps),'matrix size')
    for i,r in enumerate(reps):
        row = [0]*len(reps)
        for x in group:
            row[cl[times(x,r)]]+=counts[cl[x]]
        require(row==matrix[i] and sum(row)==G**2,'class convolution')
    # The polynomial kills the centred point mass at identity. Translation
    # gives all other centred point masses, spanning the mean-zero space.
    v = [G-1]+[-1]*(len(reps)-1)
    for d in FACTORS:
        require(G%d==0 and d>=5,'factor')
        v = [sum(a*b for a,b in zip(row,v))-(G//d)**2*z for row,z in zip(matrix,v)]
    require(not any(v),'nonzero polynomial residual')


def price(left,d,n,k):
    """Charge a full B block only if its affordable part repays the overlap cost."""
    ball = list(accumulate(HIST))
    net = [max(0,10*ball[min(11,23-d-i)]-ball[-1]) for i in range(12)]
    weights = sorted(sum(x*y for x,y in zip(net,row)) for row in left)
    require(0<=k<=n*G and len(weights)==G,'price count')
    cutoff = weights[(k-1)//n] if k else 0
    deficit = sum(max(0,cutoff-x) for x in weights)
    guaranteed = k*cutoff-n*deficit
    # Independent order-statistic calculation of the same lower bound.
    i,r = divmod(k,n) if n else (0,0)
    require(guaranteed==n*sum(weights[:i])+r*cutoff,'price disagreement')
    return cutoff,deficit,guaranteed


def audit(path=ROOT/'global-checker-cross.txt', cells=ROOT/'global-checker-eight.txt'):
    raw = path.read_bytes()
    lines = [line.split() for line in raw.decode().splitlines()]
    def rows(tag):
        return [[int(v) for v in row[1:]] for row in lines if row[0]==tag]
    reps, = [[bytes(ord(x)-97 for x in k) for k in r[1:]] for r in lines if r[0]=='reps']
    sizes, = rows('sizes')
    kernel, = rows('kernel')
    verify_spectrum(reps,sizes,kernel,rows('matrix'))
    turns = swap_check()
    meta,ref = read(cells)
    (n,ranks,lo,hi), = rows('scores')
    require(n==20790 and sum(k for k,s in rows('double'))==n and 0<lo<=hi<=81*G**2
            and 1<=ranks<=n and all(k>0 and 0<s<=G**2 for k,s in rows('double')),
            'coset count')
    moments = rows('moment')
    require(len(moments)==len(ref) and rows('groups')==[[meta['blocks']]]
            and lines[-1]==['groups',str(meta['blocks'])],'different run')
    keys = net = 0
    left = histogram(A)
    levels = []
    for (d,m,s,t),(d0,m0,k,*_,v) in zip(moments,ref):
        require((d,m)==(d0,m0) and s>=m and s*lo<=t<=s*hi,'moment mismatch')
        keys+=k
        hull = keys*81**2*G
        # Each fibre over a fixed edge row and two colour orbits has
        # densities p,q. Joint occupancy is at most
        # (p+q)/10 + 2*(p^2+q^2)/5. Both global sums are invariant
        # under the frame swap. Keep exact numerators until the floor.
        require(0<v<=hull<=TOTAL,'hull range')
        mean2 = min(hull*G,81*t)
        overlap = (G*hull+4*mean2)//(5*G)
        cutoff,deficit,paid = price(left,d,m,k)
        net += paid
        # Apply the same overlap inequality to the retained subcollection
        # only. Its second moment cannot exceed that of the original hull.
        selective = -((4*mean2-G*net)//(5*G))
        union = max(v,2*v-overlap,selective)
        require(union<=TOTAL,'population')
        levels.append(dict(depth=d,one_side=v,unrestricted_hull=hull,
                           second_moment_numerator=mean2,second_moment_denominator=G,
                           overlap_at_most=overlap,full_hull_bound=2*v-overlap,
                           cutoff=cutoff,deficit_per_middle=deficit,net_at_least=net,
                           selective_bound=selective,union_at_least=union))
    return dict(source_sha256=sha256(raw).hexdigest(),cells_sha256=meta['sha256'],
                swap=turns,classes=len(sizes),factors=list(FACTORS),
                double_cosets=len(rows('double')),trit_sums=ranks,
                levels=levels,positions_at_least=union,outside_at_most=TOTAL-union,
                percent_at_least=100*union/TOTAL)


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
