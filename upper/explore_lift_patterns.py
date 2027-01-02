"""Compare exact terminal-pattern failure sets to the universal union."""
import collections, mmap, struct
from pathlib import Path
M=369600
short=(1,2,3,4,5,6,7,8,10,11,19)
root=Path('data/upper')
with (root/'anchors.bin').open('rb') as fa, (root/'open-orbit9-repeat-away-counts16-96.bin').open('rb') as fb:
    ma=mmap.mmap(fa.fileno(),0,access=mmap.ACCESS_READ)
    mb=mmap.mmap(fb.fileno(),0,access=mmap.ACCESS_READ)
    a=memoryview(ma).cast('I'); b=memoryview(mb).cast('I')
    sym=len(a)-24*M
    norm=3+24*16+27*82+12*81
    pats=collections.Counter()
    for q in range(37260):
        p=norm+58*q; h=a[p]; shape=h>>8; n=h&255
        pats[(shape,tuple(sorted(set(a[p+i]>>8 for i in range(1,n+1)))))]+=1
    # Store packed Boolean masks for each pattern. Rank r is bit r.
    sizes=collections.defaultdict(list)
    masks={}
    for shape,syms in pats:
        if shape not in short: continue
        if len(syms)==1:
            count=sum(bool(b[4*(shape*M+r)]) for r in range(M))
            # The symmetry table is a permutation of ranks.
        else:
            count=0
            for r in range(M):
                if all(b[4*(shape*M+a[sym+k*M+r])] for k in syms):
                    count+=1
        sizes[len(syms)].append((count,pats[(shape,syms)],shape))
    for n,rows in sorted(sizes.items()):
        print('normalizers',n,'patterns',len(rows),'configs',sum(v for _,v,_ in rows),
              'min/max misses',min(x for x,_,_ in rows),max(x for x,_,_ in rows),
              'weighted mean',round(sum(x*w for x,w,_ in rows)/sum(w for _,w,_ in rows),2))
    a.release();b.release();ma.close();mb.close()
