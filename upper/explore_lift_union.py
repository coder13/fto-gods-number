"""Check color-label symmetries of the uniform failure union, read-only mmap."""
import itertools, mmap, os, struct, sys
from pathlib import Path
root=Path('data/upper')
short=(1,2,3,4,5,6,7,8,10,11,19)
M=369600
with open(root/'anchors.bin','rb') as fa, open(root/'open-orbit9-repeat-away-counts16-96.bin','rb') as fb:
    a=mmap.mmap(fa.fileno(),0,access=mmap.ACCESS_READ)
    b=mmap.mmap(fb.fileno(),0,access=mmap.ACCESS_READ)
    av=memoryview(a).cast('I'); bv=memoryview(b).cast('I')
    sym=len(av)-24*M
    rank=sym-(1<<24)
    # A rank is bad before symmetries when at least one shape is incomplete.
    bad=bytearray(any(bv[4*(q*M+r)] for q in short) for r in range(M))
    union=bytearray(any(bad[av[sym+w*M+r]] for w in range(24)) for r in range(M))
    print('union ranks',sum(union))
    assert sum(union)==78975
    # Construct packed words for the union by enumerating balanced colourings.
    packed=set()
    pos=tuple(range(12))
    for aa in itertools.combinations(pos,3):
        rem=tuple(i for i in pos if i not in aa)
        for bb in itertools.combinations(rem,3):
            rem2=tuple(i for i in rem if i not in bb)
            for cc in itertools.combinations(rem2,3):
                v=sum(1<<(2*i) for i in bb)+sum(2<<(2*i) for i in cc)
                dd=tuple(i for i in rem2 if i not in cc)
                v+=sum(3<<(2*i) for i in dd)
                r=av[rank+v]
                if union[r]: packed.add(v)
    assert len(packed)==sum(union)
    def table(p):
        return [[sum(p[(v>>(2*j))&3]<<(2*j) for j in range(4))<<(8*k)
                 for v in range(256)] for k in range(3)]
    stable=[]
    for p in itertools.permutations(range(4)):
        t=table(p)
        if all((t[0][v&255]|t[1][v>>8&255]|t[2][v>>16]) in packed for v in packed):
            stable.append(p)
    print('colour-only stabilizer',len(stable),stable)
    # Test joint site and colour symmetries within the fixed-corner group.
    # A necessary test on 32 distinct words cheaply rejects almost all pairs.
    with open(root/'all01.plans','rb') as fp:
        _,_,n=struct.unpack('<III',fp.read(12))
        fp.seek(4*n,1)
        corners=[fp.read(12) for _ in range(960)]
    def gather_table(q):
        d=[0]*12
        for i,j in enumerate(q): d[j]=2*i
        return [[sum(((v>>(2*j))&3)<<d[4*k+j] for j in range(4))
                 for v in range(256)] for k in range(3)]
    def apply(t,v): return t[0][v&255]|t[1][v>>8&255]|t[2][v>>16]
    ct=[(p,table(p)) for p in itertools.permutations(range(4))]
    samples=sorted(packed)[::max(1,len(packed)//64)][:64]
    joint=[]
    for q in corners:
        gt=gather_table(q)
        vs=[apply(gt,v) for v in samples]
        for p,tt in ct:
            if all(apply(tt,v) in packed for v in vs):
                if all(apply(tt,apply(gt,v)) in packed for v in packed):
                    joint.append((list(q),p))
    print('joint fixed-corner / colour stabilizer',len(joint),joint[:16])
    # For a fixed valid corner c=identity, measure survival after each
    # prefix of the planned routes. This is a witness of a nonempty union
    # sieve, not a physical unsolvable state.
    counts=[]
    with open(root/'all01.plans','rb') as fp:
        _,n,nr=struct.unpack('<III',fp.read(12)); fp.seek(4*nr+960*12,1)
        for _ in range(n):
            slot,k=struct.unpack('<II',fp.read(8))
            if not k: continue
            fp.read(12)
            hs=[fp.read(12) for _ in range(k-1)]
            if k < 12: continue
            live=list(packed)
            sizes=[len(live)]
            for h in hs:
                gt=gather_table(h)
                live=[v for v in live if apply(gt,v) in packed]
                sizes.append(len(live))
                if not live: break
            counts.append((slot,sizes))
            if len(counts)==20: break
    print('fixed identity corner, first 20 plans with >=12 routes')
    for slot,sizes in counts: print(slot,sizes)
    av.release();bv.release();a.close();b.close()
