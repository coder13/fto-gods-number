"""Global size bounds for two checkerboard ends and a short unrestricted middle.

An end may also contain b a b^-1 at cost three. No state is credited by
this calculation. A ceiling exceeding the puzzle size does not imply coverage.
"""
import json
from collections import Counter
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from model import solved, moves, rotations, require, step, group_actions, identity, play, undo

HERE = Path(__file__).resolve().parent
SIZE = 31408133379194880000000
D = 23
A = {0,1,2,5}
OPP = (7,6,3,2,5,4,1,0)
H = [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]


def generators(side):
    a = [i for i in range(16) if (i%8 in A)==side]
    b = [i for i in range(16) if i not in a]
    return [(m,) for m in a]+[(u,v,u^8) for u in b for v in a if OPP[u%8]!=v%8]


def check_model():
    for i,m in enumerate(moves):
        for j,n in enumerate(moves):
            require((step(m,n)==step(n,m))==(i%8==j%8 or OPP[i%8]==j%8),'commutation')
    images=set()
    for s in (True,False):
        g = generators(s)
        require(len(g)==len({play(identity,w) for w in g})==56,'generator count')
        for p in {p for p,c in group_actions()}:
            relabel = [next(j for j,n in enumerate(moves) if step(m,p)==step(p,n)) for m in moves]
            other = relabel[g[0][0]]%8 in A
            require({tuple(relabel[i] for i in w) for w in g}==set(generators(other)),'closure')
            if s:
                w=tuple(relabel[i] for i in g[8])
                images.update((w,tuple(undo(w))))
    require(images==set(generators(True)[8:]+generators(False)[8:]),'macro transitivity')
    with TemporaryDirectory() as name:
        exe = Path(name)/'groups'
        run(['c++','-O3','-march=native','-std=c++17',HERE/'global_double.cpp','-o',exe],check=True)
        out = check_output([exe],input=solved+b''.join(moves+rotations)).decode().splitlines()
        require([list(map(int,r.split()[2:])) for r in out if r.startswith('group ')]==[H,H],
                'subgroup count')
        require([r for r in out if r.startswith('classes ')]==['classes 0 24','classes 1 24'],'classes')
        hist,=[list(map(int,r.split()[1:])) for r in out if r.startswith('one_class ')]
    require(len(hist)==26 and sum(hist)*18==sum(H)**2,'double coset size')
    return [n*24 for n in hist]


def direct_test(one):
    # Independent direct deduplication of every left/right pair up to cost 7.
    for side in (True,False):
        g=generators(side)
        radius={identity:0}
        for i in range(4):
            for x in [x for x,d in radius.items() if d==i]:
                for w in g[:8]:
                    radius.setdefault(play(x,w),i+1)
        bins=[[x for x,d in radius.items() if d==i] for i in range(5)]
        require(list(map(len,bins))==H[:5],'direct ball')
        seen=set()
        for n in range(5):
            before=len(seen)
            for i in range(n+1):
                for x in bins[i]:
                    for w in g[8:]:
                        u=play(x,w)
                        seen.update(step(u,y) for y in bins[n-i])
            require(len(seen)-before==one[n+3],'direct composite')


def convolution(x,y):
    return [sum(x[i]*y[k-i] for i in range(k+1)) for k in range(D+1)]


def runs(limit,one=None):
    # Group by the exact number of conjugates. Each gap can use its
    # cheapest action in H, including the empty action.
    h = H+[0]*(D+1-len(H))
    layers = [h]
    for j in range(1,limit+1):
        # Group disjoint triples H g H, leaving one g between triples.
        # Replacing a triple by its cheapest representation keeps the
        # labelled action and its number of conjugates unchanged.
        if one is not None and j==1:
            layers.append(one[:D+1])
        else:
            factor,rest=(h,layers[-1]) if one is None else (one,layers[-2])
            layers.append([0]*3+[48*n for n in convolution(factor,rest)[:-3]])
    return [sum(col) for col in zip(*layers,strict=True)]


def cores():
    # The first and last opposite-axis blocks must be singletons.
    # There are four independent side choices only at length zero.
    m = [4,16,192,2304]
    while len(m)<=D:
        m.append(12*(m[-1]+m[-2]))
    return m


def brute_cores():
    totals=[4]+[0]*5
    def visit(prev,n,double):
        if not double:
            totals[n]+=1
        for k in range(4):
            if k==prev:
                continue
            for _ in range(4):
                if n<5:
                    visit(k,n+1,False)
                if n+2<5:
                    visit(k,n+2,True)
    for a in range(4):
        for _ in range(4):
            visit(a,1,False)
    require(totals==cores()[:6],'axis count')


def boundary(n):
    # A singleton b, a, b^-1 at a boundary is an absorbable token.
    # Collapse it to b^-1 (resp. b on right) to count it, not to play it.
    m=cores()
    single=6*m[n-2] if n>=3 else 0
    both=0 if n<3 else 96 if n<5 else 36*m[n-4]
    return m[n]-2*single+both,2*(single-both),both


def check_boundary():
    # Independent enumeration of the first/last three axis blocks. Each double
    # block has weight 2, four choices, and cannot enter a singleton triple.
    def blocks(axis):
        for b in (axis,axis+8,OPP[axis],OPP[axis]+8):
            yield (b,)
        for i in (axis,axis+8):
            for j in (OPP[axis],OPP[axis]+8):
                yield (i,j)
    def token(t):
        return (len(t)==3 and all(len(b)==1 for b in t)
                and (t[0][0]^8)==t[2][0] and (t[0][0]%8 in A)!=(t[1][0]%8 in A))
    # Pin the first turn by transitivity. Enumerate through length six.
    counts=[Counter() for _ in range(7)]
    def visit(prev,n,w):
        if len(w[-1])==1:
            counts[n][int(token(w[:3]))+int(token(w[-3:]))]+=16
        if n<6:
            for axis in A-{prev}:
                for b in blocks(axis):
                    if n+len(b)<=6:
                        visit(axis,n+len(b),w+[b])
    visit(0,1,[(0,)])
    for n in range(1,7):
        require(tuple(counts[n][j] for j in range(3))==boundary(n),'boundary count')


def capacity(limit,one=None,absorb=True):
    sides = runs(limit,one)
    full=sides if not limit else [a-b for a,b in zip(sides,runs(limit-1,one),strict=True)]
    coefficients=[convolution(a,b) for a,b in ((sides,sides),(sides,full),(full,full))]
    volumes=[]
    bins=[]
    weights=[]
    for i,n in enumerate(cores()):
        before = volumes[-1] if volumes else 0
        counts=boundary(i) if absorb else (n,0,0)
        require(min(counts)>=0 and sum(counts)==n,'partition')
        row=[sum(c[:D+1-i]) for c in coefficients]
        weights.append(row)
        bins.extend(zip(row,counts))
        volumes.append(before+sum(w*c for w,c in zip(row,counts)))
    before=tickets=0
    for w,n in sorted(bins,reverse=True):
        if before<SIZE:
            tickets += min(n,ceildiv(SIZE-before,w))
        before+=w*n
    first=next(i for i,v in enumerate(volumes) if v>=SIZE)
    # At most 48 spatial images and 11,520 corner assignments per
    # canonical family. Uncovered means outside this construction only.
    at_cap=ceildiv(SIZE-volumes[first-1],48*11520)
    # One canonical specified core with fixed end types can have at
    # most 48 spatial images, and we also allow its inverse. This
    # bound counts *normalized* core orbits, not programs or kernels.
    return dict(max_conjugates_per_end=limit,first_not_ruled_out=first,
                minimum_normalized_cores=tickets,minimum_core_symmetry_pairs=(tickets+95)//96,
                minimum_families_outside_at_previous_depth=at_cap,
                per_core=weights,upper_counts=volumes)


def ceildiv(n,d):
    return (n+d-1)//d


def month():
    census=json.loads((HERE/'results/symmetry-census.json').read_text())
    families=sum(census['body_classes_by_stabilizer'].values())
    states=sum(census['full_state_classes_by_stabilizer'].values())
    require(sum((48//int(k))*n for k,n in census['full_state_classes_by_stabilizer'].items())==SIZE,
            'state count')
    # Rounded-up average marginal coverage over all proof objects, including
    # overlap and amortized setup. A state orbit is already symmetry-reduced.
    seconds=720*3600
    return [dict(objects_per_second=rate,objects=rate*seconds,
                 minimum_family_equivalents=ceildiv(families,rate*seconds),
                 minimum_state_orbits=ceildiv(states,rate*seconds))
            for rate in (1,1000,10**6,10**9)]


def inventory():
    from neighbor_seeds import canonical
    root=HERE/'results'
    prior=json.loads((root/'global-return-report.json').read_text())
    observed=set()
    counts=[]
    for path in ('global-return-completed.tsv','family-wave/seams-additional.txt'):
        rows=(root/path).read_text().splitlines()
        for line in rows:
            b=bytes.fromhex(line.split()[0])
            require(len(b)==36 and b==canonical(b)[0] and b not in observed,'family union')
            observed.add(b)
        counts.append(len(rows))
    require(counts[0]==prior['complete_native'],'prior count')
    # Positive rows in partly covered families may overlap the new
    # completions. No new individual-state total is inferred here.
    return dict(prior=counts[0],additional=counts[1],complete=len(observed),
                incomplete=prior['total_families']-len(observed))


def prefixes(w,side,k):
    g=set(generators(side))
    pos={0:0}
    for i in range(len(w)):
        if i in pos:
            for n in (1,3):
                if i+n<=len(w) and tuple(w[i:i+n]) in g:
                    j=pos[i]+int(n==3)
                    if j<=k:
                        pos[i+n]=min(pos.get(i+n,k+1),j)
    return set(pos)


def split(w,k):
    def lengths(v):
        return prefixes(v,True,k)|prefixes(v,False,k)
    left,right=lengths(w),lengths(undo(w))
    return min(len(w)-i-j for i in left for j in right if i+j<=len(w))


def pilot():
    from global_gaps import answers
    bank=answers([HERE/'results/global-splice-answers.tsv'])
    out={}
    for d in range(20,24):
        rows=[w for w in bank.values() if len(w)==d]
        hist={k:Counter() for k in (0,1,2,7)}
        for w in rows:
            prev=d
            for k in hist:
                m=split(w,k)
                require(m<=prev,'split monotonicity')
                hist[k][m]+=1
                prev=m
        out[d]=dict(solutions=len(rows),min_literal_middle={
            k:[t[i] for i in range(d+1)] for k,t in hist.items()})
    return out


def main():
    one=check_model()
    direct_test(one)
    brute_cores()
    check_boundary()
    print(json.dumps(dict(positions=SIZE,budget=D,group_histogram=H,
        normalized_core_counts=cores(),one_conjugate=one,
        boundary_counts=[boundary(i) for i in range(D+1)],
        raw=[capacity(k,absorb=False) for k in (0,1,2,3,7)],
        absorbed=[capacity(k) for k in (0,1,2,3,7)],
        compressed=[capacity(k,one) for k in (0,1,2,3,7)],
        month=month(),inventory=inventory(),literal_split_pilot=pilot()),indent=2))


if __name__=='__main__':
    main()
