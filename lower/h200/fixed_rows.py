"""Find corners fixed by the entire stabilizer. A priority signal only."""
from model import group_actions,step,corner_tree,play,solved
from functools import lru_cache
from run import parse
import sys

@lru_cache(None)
def fixed(a):
    return frozenset(c for c in corner_tree() if step(a[1],step(c,a[0][:24]))==c)

def rows(base):
    x=play(solved,parse(base))
    actions=[a for a in group_actions() if step(a[1],step(x,a[0]))[24:]==x[24:]]
    return frozenset.intersection(*(fixed(a) for a in actions))

if __name__=='__main__':
    for i,line in enumerate(open(sys.argv[1]),31):
        n,g,w=line.split()
        corners=rows(w)
        print(i,g,len(corners),*(c.hex() for c in sorted(corners)),flush=True)
