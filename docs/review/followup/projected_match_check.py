"""Independent bidirectional recount of normalized projected words by last face."""
from collections import Counter,defaultdict
from projected_pack import *
from operator import itemgetter
alphabet=list(range(16))
def mul(p,q):return bytes(p[i] for i in q)
opp={}
for i in range(8):
    opp[i],=[j for j in range(8) if j!=i and mul(moves[i],moves[j])==mul(moves[j],moves[i])]
M=[itemgetter(*(side.index(moves[k][i]) for i in side)) for k in alphabet]
B=set(model[29])
def permitted(i,j):
    return i==-1 or j==-1 or (i!=j and (opp[i]!=j or i<j))
def initial(q):return Counter({(q,-1):1})
def grow(t,d,rev):
    out=Counter()
    for (z,f),n in t.items():
        for m in alphabet:
            j=m%8
            if rev:
                if not permitted(j,f):continue
            else:
                if not permitted(f,j) or (d==0 and j in B) or (d==1 and j==opp[f]):continue
            out[(M[m](z),j)]+=n
    return out
a=initial(tuple(frame[j] for j in side));b=initial(tuple(want))
lefts=[a];rights=[b]
for i in range(5):
    lefts.append(grow(lefts[-1],i,False))
    rights.append(grow(rights[-1],i,True))
for n in range(1,11):
    i=max(1,n//2)
    t=defaultdict(list)
    for (z,f),v in rights[n-i].items():t[z].append((f,v))
    count=sum(u*v for (z,f),u in lefts[i].items() for g,v in t[z] if permitted(f,g) and (i>1 or g!=opp[f]))
    assert count==[0,0,0,0,0,2,18,120,1639,18996,237029][n]
    print(n,count)
assert tuple(frame[j] for j in side)!=tuple(want)
