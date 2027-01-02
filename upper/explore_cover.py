"""Inspect the stabilizer action on canonical ORW1 keys using existing ANC1/REL1."""
import mmap, struct
from pathlib import Path
from collections import Counter
D=Path('data/upper')
C,E,M,Q=11520,81,369600,37260
def mm(path):
    with (D/path).open('rb') as f:
        return mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
a=mm('anchors.bin')
def u(i): return struct.unpack_from('<I',a,4*i)[0]
assert u(0)==0x414e4331
rename=[tuple(u(3+16*k+m) for m in range(16)) for k in range(24)]
ident=rename.index(tuple(range(16)))
orb=3+24*16
pat=orb+27*82+12*E
roots={}
for q in range(Q):
    head=u(pat+58*q)
    ways=[u(pat+58*q+1+j) for j in range(head&255)]
    if ident*256 in ways:
        roots[head>>8]=q
assert len(roots)==27
stabs={}
for i,q in sorted(roots.items()):
    head=u(pat+58*q)
    ways=[u(pat+58*q+1+j) for j in range(head&255)]
    stabs[i]=[(w>>8,w&255) for w in ways]
    assert (ident,0) in stabs[i]
print('identity',ident,'stabilizer orders',Counter(map(len,stabs.values())))
for i,w in stabs.items():
    print(i,'root',roots[i],'stabilizer (sym, A-shift)',w)
# On a canonical root, A moves fix normalized B labels. Thus the root's
# stabilizer acts on these labels by the SYM permutation alone.
symoff=pat+58*Q+C*16+2*(C*E)+(1<<24)
def sy(k,v): return u(symoff+k*M+v)
assert all(sy(ident,v)==v for v in range(0,M,997))
counts={}
for i,ways in stabs.items():
    ks=[k for k,e in ways]
    if len(ks)==1:
        counts[i]=(M,0,0,0)
        continue
    nontriv=orbits=fixed=0
    for v in range(M):
        image=[sy(k,v) for k in ks]
        size=len(set(image))
        assert all(0<=x<M for x in image)
        if v==min(image): orbits+=1
        nontriv+=size>1
        fixed+=len(image)>size
    counts[i]=(orbits,nontriv,fixed,len(ks))
print('shape (label orbits, moved labels, non-free labels, root stabilizer):')
for i,x in counts.items(): print(i,*x)
print('all label orbits',sum(x[0] for x in counts.values()),
      'raw keys',27*M,'moved',sum(x[1] for x in counts.values()))
# The physical faces U,F,BR,BL have internal generator indices 14,8,2,4.
# Internal wide turns have the same clockwise convention as the front face.
ag=[14,8,2,4]
def edge_map(k,e):
    out=0
    for j,m in enumerate(ag):
        n=rename[k][m]
        axis=next(i for i,g in enumerate(ag) if n in (g,g^1))
        out+=((e//3**j%3)*(1+(n!=ag[axis]))%3)*3**axis
    return out
def plus(e,f): return sum(((e//3**j+f//3**j)%3)*3**j for j in range(4))
r=mm('relative.bin')
assert r[:4]==b'REL1'
def cs(c,k): return struct.unpack_from('<H',r,4+2*(24*c+k))[0]
def transform(i,k,t,h):
    e,c=divmod(h,C)
    return plus(t,edge_map(k,e))*C+cs(c,k)

# Check the proposed affine action against actual ORW1 score images.
import random
rng=random.Random(291)
sample=[]
for i,ways in stabs.items():
    if len(ways)>1:
        sample.extend((i,rng.randrange(M)) for _ in range(20))
wanted={ (i,sy(k,v)) for i,v in sample for k,t in stabs[i] }
rows={}
with (D/'h200.ldDiOuwD/words.bin').open('rb',buffering=1024*1024) as f:
    assert struct.unpack('<4I',f.read(16))==(0x3157524f,27*M,96,16)
    for i in range(27):
        for v in range(M):
            n=struct.unpack('<I',f.read(4))[0]
            raw=f.read(12*n)
            if (i,v) in wanted:
                rows[i,v]=[s for s,_,_ in struct.iter_unpack('<3I',raw)]
assert len(rows)==len(wanted)
hits=total=0
for i,v in sample:
    for k,t in stabs[i]:
        if k==ident: continue
        dest=set(rows[i,sy(k,v)])
        for s in rows[i,v]:
            d,h=s>>20,s&0xfffff
            z=(d<<20)|transform(i,k,t,h)
            hits+=z in dest
            total+=1
print('affine score image present in ORW1',hits,'/',total,'sample keys',len(sample))
