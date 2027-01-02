"""Lightweight route-set invariants for FTO uniform plans. No certificates inferred."""
import collections, struct, sys
from itertools import combinations
from pathlib import Path
I=bytes(range(12))
def mul(a,b): return bytes(a[i] for i in b)
def inv(a):
    r=bytearray(12)
    for i,j in enumerate(a): r[j]=i
    return bytes(r)
def cycle(a):
    seen=0; lens=[]
    for i in range(12):
        if (seen>>i)&1: continue
        n=0
        while not (seen>>i)&1:
            seen|=1<<i; n+=1; i=a[i]
        lens.append(n)
    return tuple(sorted(lens))
def main(path,limit):
    with open(path,'rb') as f:
        magic,n,m=struct.unpack('<III',f.read(12)); assert magic==0x31534c50
        f.seek(4*m,1)
        corners=[f.read(12) for _ in range(960)]
        cs=set(corners)
        assert len(cs)==960 and I in cs
        assert all(mul(a,b) in cs for a in corners for b in corners)
        conjugators=[(inv(q),q) for q in corners]
        byn=collections.Counter(); groups=collections.defaultdict(list); exact=collections.Counter()
        def equivalent(a,b):
            # Anchor can be chosen independently in the target. Fix the
            # source anchor and one nonidentity relative permutation.
            targets={}
            for v in b:
                shifted=frozenset(mul(inv(v),w) for w in b)
                for t in shifted:
                    if t!=I: targets.setdefault(t,[]).append(shifted)
            ref=next((t for t in a if t!=I),None)
            if ref is None: return True
            for qi,q in conjugators:
                ref2=mul(qi,mul(ref,q))
                if ref2 not in targets: continue
                v=frozenset(mul(qi,mul(t,q)) for t in a)
                if v in targets[ref2]: return True
            return False
        for _ in range(min(n,limit)):
            slot,k=struct.unpack('<II',f.read(8))
            if not k: continue
            first=f.read(12); assert sorted(first)==list(I)
            h=[I]+[f.read(12) for j in range(k-1)]
            assert all(sorted(p)==list(I) for p in h)
            byn[k]+=1
            # All pair relative cycle types are invariant under arbitrary
            # simultaneous conjugation and under choice of reference route.
            key=(k,tuple(sorted(cycle(mul(inv(a),b)) for a,b in combinations(h,2))))
            bucket=groups[key]
            if not any(equivalent(h,old) for old in bucket):
                bucket.append(h)
                exact[k]+=1
        print('sample',min(n,limit),'nonempty',sum(byn.values()))
        print('routes, slots, necessary signatures, exact uniform classes')
        for k in sorted(byn): print(k,byn[k],sum(key[0]==k for key in groups),exact[k])
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]))
