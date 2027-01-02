"""Count global body and full-state inversion savings in the monochromatic stratum."""
from collections import Counter
from itertools import permutations,product
from math import factorial
from operator import itemgetter
from pathlib import Path
import json
from body_census import fixed_edges,A,B
from model import group_actions,solved,require,parity
from inverse_six_test import inverse_corners

def inverse(p):return bytes(p.index(i) for i in range(len(p)))
def compose(p,q):return q.translate(p.ljust(256,b'\0'))

def roots(z,sign):
    # An unpaired odd cycle has one same-length square root. Pairing
    # two cycles forms an even-length cycle and changes the sign.
    todo=set(range(len(z)))
    lengths=Counter()
    while todo:
        j=min(todo);d=0
        while j in todo:todo.remove(j);d+=1;j=z[j]
        lengths[d]+=1
    counts=[1,0]
    for size,n in lengths.items():
        new=[0,0]
        for pairs in range(n//2+1):
            left=n-2*pairs
            if left and size%2==0:continue
            k=factorial(n)*size**pairs//(factorial(left)*2**pairs*factorial(pairs))
            for i in (0,1):new[(i+pairs)%2]+=counts[i]*k
        counts=new
    return counts[sign]

def centers():
    u,v=[sorted({solved[j]-36 for j in palette}) for palette in (A,B)]
    for x,y in product(permutations(u),permutations(v)):
        d=dict(zip(u+v,x+y))
        yield bytes(d[i] for i in range(8))

def actions():
    result={}
    for p,c in group_actions():
        a=bytes(i-24 for i in c[24:36])
        b=bytes(i-24 for i in p[24:36])
        d=dict(zip(solved[36:],(solved[i] for i in p[36:])))
        require(all(d[solved[j]]==solved[p[j]] for j in range(36,60)),'bad site action')
        result[a,b]=(p,c,bytes(i-36 for i in c[36:44]),bytes(d[i]-36 for i in range(36,44)))
    require(len(result)==576,'edge actions not faithful')
    return result

from functools import cache

def matrices():
    rows=[r for r in product(range(4),repeat=4) if sum(r)==3]
    for x,y,z in product(rows,repeat=3):
        w=tuple(3-i-j-k for i,j,k in zip(x,y,z))
        if min(w)>=0:yield bytes(x+y+z+w)
MATS=list(matrices())
@cache
def fixed_tables(p):
    pull=itemgetter(*p)
    return sum(bytes(pull(x))==x for x in MATS)

def grouped(e,f,twist):
    # Output cell (a,b) reads input (f(a), e^-1(b)), transposed for inversion.
    cols=inverse(e)
    u,v=[sorted({solved[j]-36 for j in palette}) for palette in (A,B)]
    parts=[[(x,y) for x in a for y in a] for a in (u,v)]
    pull={key:((cols[y],f[x]) if twist else (f[x],cols[y]))
          for part in parts for key in part for x,y in [key]}
    if pull[parts[0][0]] in parts[0]:
        return fixed_tables(tuple(parts[0].index(pull[x]) for x in parts[0]))*fixed_tables(tuple(parts[1].index(pull[x]) for x in parts[1]))
    return fixed_tables(tuple(parts[0].index(pull[pull[x]]) for x in parts[0]))

def main():
    inv=inverse_corners()
    require(all(inv[v]==u for u,v in inv.items()),'corner involution')
    rows=list(centers())
    actions_by_edge=actions()
    totals=[0]*8
    for (a,b),(p,c,e,f) in actions_by_edge.items():
        ip,ic,ie,iff=actions_by_edge[inverse(b),inverse(a)]
        require(ie==inverse(f) and iff==inverse(e),'inverse does not normalize centers')
        pull=itemgetter(*p[:24]);cl=c.ljust(256,b'\0')
        pull2=itemgetter(*ip[:24]);cl2=ic.ljust(256,b'\0')
        one=two=0
        for x,y in inv.items():
            z=bytes(pull(x)).translate(cl)
            require(inv[z]==bytes(pull2(y)).translate(cl2),'corner normalization')
            one+=x==z;two+=y==z
        n=fixed_edges(p,c)*sum(compose(e,compose(x,f))==x for x in rows)
        m=roots(compose(a,inverse(b)),parity(b))*sum(compose(e,compose(inverse(x),f))==x for x in rows)
        ng=fixed_edges(p,c)*grouped(e,f,False)
        mg=roots(compose(a,inverse(b)),parity(b))*grouped(e,f,True)
        for i,v in enumerate((n,m,n*one,m*two,ng,mg,ng*one,mg*two)):totals[i]+=v
    require(all(v%576==0 for v in totals),'Burnside denominator')
    census=json.loads((Path(__file__).parent/'results/symmetry-census.json').read_text())
    for i,label in [(0,'body'),(2,'full_state')]:
        total=sum(census[label+'_classes_by_stabilizer'].values())
        n,fixed=[v//576 for v in totals[i:i+2]]
        require((n-fixed)%2==0 and fixed<=n,'non-integral pairs')
        cut=(n-fixed)//2
        print(label,'total',total,'mono',n,'mixed',total-n,'fixed',fixed,'pairs',cut,'after',total-cut)
        gn,gf=[v//576 for v in totals[i+4:i+6]]
        require((gn-gf)%2==0 and gf<=gn,'non-integral group pairs')
        print('grouped',label,gn,'fixed',gf,'pairs',(gn-gf)//2,'mixed pairs',(gn-gf)//2-cut)
    print('per-palette matrices',len(MATS))
    for n in range(1,8):
        roots_by_perm=Counter((compose(x,x),parity(x)) for x in map(bytes,permutations(range(n))))
        for z in map(bytes,permutations(range(n))):
            require(all(roots(z,s)==roots_by_perm[z,s] for s in [0,1]),'square root discrepancy')
    print('checked both root parities on S1 through S7')

if __name__=='__main__':main()
