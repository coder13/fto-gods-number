"""Select costed offsets outside both halves of the previous symmetry closure."""
from global_checker_swap_stripes import rows,oriented,identity,step,rotations,moves,play,solved,trits,btrits,B,require,EXCLUDED
from global_checker_stripe_symmetry import preserves
from global_checker_reverse_rows import valid,marks
from global_checker_rectangle_data import A
from model import allow,group_actions
from itertools import product
from collections import Counter
from time import perf_counter
from functools import lru_cache
import sys

def apply(x,pair):
    p,c=pair
    return p.translate(x+bytes(196)).translate(c)

def reps():
    sides=[{},{}]
    for p,c in group_actions():
        sides[int(not preserves(p))][c]=p
    require(all(len(s)==24 for s in sides),'side order')
    for s in sides:
        require(all((step(p,r),c) in group_actions() for c,p in s.items() for r in rotations),'coset')
    return [[(p,c+bytes(196)) for c,p in s.items()] for s in sides]

def candidates():
    for w in product(range(16),range(16),B+tuple(f+8 for f in B)):
        if not allow[16*w[0]+w[1]] or not allow[16*w[1]+w[2]]:continue
        x=play(solved,w)
        direct=len(set(marks(x)))==12
        for i in range(81):
            y=play(x,trits(i))
            if direct or valid(y):yield y,(*w,i,int(direct))

def main(out):
    start=perf_counter()
    side,swap=reps()
    old={oriented(apply(x,q)) for x,_,_ in rows() for q in side}
    choices={}
    occupied=set(old)
    for y,code in candidates():
        if oriented(y) in occupied:continue
        orbit={oriented(apply(y,q)) for q in side}
        require(not orbit&occupied,'orbit closure')
        occupied.update(orbit)
        if len(orbit)==24:choices[min(orbit)]=(y,code,orbit)
    selected={z:k for k,(_,_,orb) in choices.items() for z in orb}
    print('old keys',len(old),'combined',len(occupied),'free new',len(choices))
    tails=[play(identity,btrits(i)) for i in range(81)]
    taken=Counter()
    result=[]
    for k,(x,code,_) in sorted(choices.items()):
        bits=0
        for i,t in enumerate(tails):
            y=step(x,t)
            z=oriented(apply(y,swap[0]))
            if z in old:taken['old']+=1;continue
            if z in selected and selected[z]<=k:taken['tie' if selected[z]==k else 'later']+=1;continue
            bits|=1<<i
            taken['kept']+=1
            taken['mass']+=11519*(11520-int(i in EXCLUDED))
        if bits:result.append((*code,hex(bits)))
    print('rows',len(result),'direct',sum(r[4] for r in result),'counts',taken,'seconds',perf_counter()-start)
    if out:
        with open(out,'x') as f:
            for r in result:print(*r,sep='\t',file=f)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else None)
