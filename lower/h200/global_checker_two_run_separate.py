"""Check disjoint fixed-edge products using two palettes and corner cancellation."""
from global_checker_two_run_sample import *
from itertools import combinations
from global_checker_rectangle_membership import pairs,tags
from pathlib import Path
from itertools import islice
import sys

zones=[tuple(36+3*f+j for f in side for j in range(3)) for side in sides]
def proj(x,z):return bytes(x[i] for i in z)
def split(row,banks):
    s=row['side']
    w=[int(m,16) for m in row['opening']]
    require(len(w)==12,'opening')
    x=play(frames[row['frame']],w)
    L=banks[s][groups[s][row['a']]]
    R=banks[1-s][groups[1-s][row['b']]]
    require(edge(play(x,L[0][1]+R[0][1]))==target,'edge')
    first=zones[1-s]
    second=zones[s]
    require(len({proj(p,second) for p,_ in L})==1 and
            len({proj(q,first) for q,_ in R})==1,'constant projection')
    require(all(set(proj(q,first))==set(first) for q,_ in R),'palette invariance')
    u=[bytes(x[p[R[0][0][i]]] for i in first) for p,_ in L]
    v=[bytes(x[L[0][0][q[i]]] for i in second) for q,_ in R]
    # A collision with either factor equal would force equality of
    # the other, by cancellation and the twelve distinct ordered tags.
    require(len(set(tags(x)))==12 and all(set(tags(p))==set(pairs) for p,_ in L+R)
            and all(len({p[:24] for p,_ in t})==len(t) for t in (L,R)), 'free')
    a,b=[sum(len(w)<=5 for _,w in lr) for lr in (L,R)]
    counts=(a*(len(R)-b),(len(L)-a)*b,a*b)
    if 'only56' in row:require(counts==tuple(row[k] for k in ('only56','only65','both')),'price')
    def index(colors,bank):
        buckets=defaultdict(list)
        for color,pair in zip(colors,bank):buckets[color].append(pair)
        return buckets
    return (index(v,R),index(u,L))[::1-2*s],sum(counts),s,x

def residual(row,common):
    idx,_,s,x=row
    for a in common[1-s]:
        for p,u in idx[1-s][a]:
            for b in common[s]:
                for q,v in idx[s][b]:
                    if len(u)+len(v)<=11:
                        yield bytes(x[p[q[i]]] for i in range(60))

def main(path):
    data=json.loads(Path(path).read_bytes()) if path else None
    start=time.monotonic()
    banks=list(map(short,sides))
    mid=time.monotonic()
    inputs=data['rows'] if data else [
        dict(side=s,opening=''.join(format(m,'x') for m in w),frame=f,a=a,b=b)
        for s in range(2) for trial,w,f,a,b in islice(sample(s),32)]
    require(len(inputs)==(8 if data else 64),'complete panel')
    print('openings',len({r['opening'] for r in inputs}),'arrivals',len(inputs))
    generated=time.monotonic()
    rows=[split(r,banks) for r in inputs]
    sep=Counter()
    tests=0
    losses=0
    internal=0
    shared=[set() for _ in rows]
    for row in rows:
        tied=[{k for k,v in a.items() if len(v)>1} for a in row[0]]
        if all(tied):
            states=list(residual(row,tied))
            internal+=len(states)
            losses+=len(states)-len(set(states))
    for i,j in combinations(range(len(rows)),2):
        x,y=rows[i],rows[j]
        common=[a.keys()&b.keys() for a,b in zip(x[0],y[0])]
        sep[tuple(map(bool,common))]+=1
        if all(common):
            left,right=set(residual(x,common)),set(residual(y,common))
            tests+=len(left)+len(right)
            shared[j].update(left&right)
    print('residual states',tests)
    total=sum(r[1] for r in rows)
    overlap=sum(map(len,shared))
    distinct=total-losses-overlap
    if data:require(data['distinct']==distinct,'total')
    print('products',total,'self tests',internal,'loss',losses,'cross loss',overlap,
          'distinct',distinct,sep,'setup/sample/count',mid-start,generated-mid,time.monotonic()-generated)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else None)
