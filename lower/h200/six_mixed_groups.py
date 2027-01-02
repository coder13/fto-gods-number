"""Group mixed targets sharing edges and a three-cycle of center colors."""
from collections import defaultdict, Counter
from model import require
from order_six import targets
from order_six_followup import combined
from six_mixed import opportunities

ID=bytes(range(36,44))

def partition(x):
    d={}
    return bytes(d.setdefault(j,len(d)) for j in x)

def perm(a,b):
    d=dict(zip(a,b))
    require(all(d[u]==v for u,v in zip(a,b)),'different partitions')
    p=bytes(d[u] for u in ID)
    require(bytes(sorted(p))==ID,'not a permutation')
    return p

def mul(a,b):
    return bytes(a[j-36] for j in b)

def order(p):
    q=ID
    for i in range(1,13):
        q=mul(q,p)
        if q==ID:return i
    raise ValueError('order')

def main():
    q=targets();done=combined(q)
    classes=defaultdict(list)
    for i,t in enumerate(q):
        if i not in done and opportunities(t)>1:
            classes[t[24:36],partition(t[36:])].append(i)
    print('mixed',sum(map(len,classes.values())),'partitions',len(classes))
    counts=Counter()
    for ids in classes.values():
        a=q[ids[0]][36:]
        P={perm(a,q[i][36:]) for i in ids}
        cycle=any(order(p)==3 and P<={ID,p,mul(p,p)} for p in P)
        counts[len(P),tuple(sorted((order(p),sum(u!=v for u,v in zip(p,ID))) for p in P)),cycle]+=1
    for k,n in counts.most_common():print(k,n)
    print('full batches',sum(len(v)==18 for v in classes.values()))
    for v in [v for v in classes.values() if len(v)==18][:3]:print(v)

if __name__=='__main__':main()
