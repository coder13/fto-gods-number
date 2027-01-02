"""Count edge-compatible six-run tuples without expanding centers or corners."""
from collections import Counter,defaultdict
from global_checker_route import A,B,factor
from global_checker_interleaved_fiber import inv,mul,proj
from model import identity

def trits(faces):
    support=set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
    gen=[m for f in faces for m in (f,f+8)]
    group,arcs=factor(gen,support)
    d=[255]*len(group);d[0]=0;q=[0]
    for i in q:
        for j in arcs[i]:
            if d[j]==255:d[j]=d[i]+1;q.append(j)
    assert len(q)==81
    return [proj(p,tuple(range(24,36))) for p in group],d

def main():
    a,da=trits(A);b,db=trits(B)
    target=bytes(v-24 for v in bytes.fromhex('201b18231c1d1e1f1a212219'))
    suffix=defaultdict(Counter)
    for l,q in enumerate(b):
      for m,p in enumerate(a):
        qp=mul(q,p)
        for n,r in enumerate(b):suffix[mul(qp,r)][db[l]+da[m]+db[n]]+=1
    h=Counter()
    for i,p in enumerate(a):
      for j,q in enumerate(b):
        pq=mul(p,q)
        for k,r in enumerate(a):
            key=mul(inv(mul(pq,r)),target)
            for d,n in suffix.get(key,{}).items():
                h[da[i]+db[j]+da[k]+d]+=n
    return dict(histogram=dict(sorted(h.items())),
                matching23=sum(n for d,n in h.items() if d<=23),
                scope='Edge-only lower prices, frame 0 ABABAB. No center or corner constraints.')
if __name__=='__main__':
    import json
    print(json.dumps(main(),indent=2))
