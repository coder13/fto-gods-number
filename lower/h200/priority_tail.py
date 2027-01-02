"""Choose unresolved families for the next worker. Never certify a miss.

Consume the previous queue and log. Preserve an unfinished family and
the remaining order-12 jobs first. Then use the depth-25 screen as a
priority signal across order-8 bodies. Recheck the archived index for
any claimed eliminations independently.
"""
from collections import Counter
from pathlib import Path
from model import require
import sys

def counts(f):
    return Counter(int(s.split()[1]) for s in f.read_text().splitlines())

def order(root):
    fast=root/'fast'
    nextdir=root/'next'
    jobs=list(map(int,(fast/'jobs').read_text().split()))
    done=set()
    last=None
    for row in (fast/'fleet.log').read_text().splitlines():
        w=row.split()
        if not w: continue
        if w[0]=='start': last=int(w[1])
        if w[0]=='progress' and len(w)==7 and w[5]=='11520':
            done.add(int(w[1]))
        if w[0]=='completed' and w[2]=='23':
            raise ValueError('check prior negative result before proceeding')
    require(last is not None and 1375 in done,'unexpected prior search')
    queued=[i for i in jobs if (i>=1376 or i==last) and i not in done]
    size={int(s.split()[0]):int(s.split()[2]) for s in (nextdir/'fixed').read_text().splitlines()}
    u=counts(nextdir/'miss23')
    v=counts(nextdir/'miss25')
    h=counts(nextdir/'hard25')
    bodies=[i for i in u if i not in done and i not in queued]
    bodies.sort(key=lambda i:(-h[i],-v[i],-u[i],-size[i],i))
    result=queued+bodies
    require(len(set(result))==len(result) and not done.intersection(result),'repeated family')
    require(all(i in done or i in result for i in jobs),'lost job')
    return result

if __name__=='__main__': print(*order(Path(sys.argv[1])))
