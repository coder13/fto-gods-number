"""Tightness of the fixed-list count against the 413724 inequalities only."""
from model import moves,group_actions,step,identity
from pathlib import Path
from itertools import accumulate
from collections import Counter
import sys

def audit(file):
    actions=set()
    for p,c in group_actions():
        inv=bytes(p.index(i) for i in identity)
        actions.add(tuple(moves.index(step(inv,step(m,p))) for m in moves))
    assert len(actions)==48
    prices={}
    gross=Counter()
    for line in file.read_text().splitlines():
        if not line.startswith('offer '):continue
        a,b,t,n,x=map(int,line.split()[1:])
        assert (a,b) not in prices and n>=x
        orbit={(g[a],g[b]) for g in actions}
        assert len(orbit)==48 and min(orbit)==(0,[1,3,9,11][t])
        prices[a,b]=n-x
        gross[t]+=n
    assert len(prices)==192
    assert gross[0]+gross[2]==559500429353272
    assert gross[1]+gross[3]==535157618073750
    need=280143725971846
    def name(k):return '%x%x'%k
    byprice=sorted(prices,key=lambda k:(-prices[k],k))
    draws=list(accumulate(prices[k] for k in byprice))
    n=next(i+1 for i,x in enumerate(draws) if x>=need)
    print('adaptive',n,'previous gap',need-draws[n-2],'margin',draws[n-1]-need)
    print('adaptive choices',' '.join(map(name,byprice[:n])))
    # Requiring a stabilizer-invariant list at the oriented edge pairs
    # the signed choices. Recover the actual stabilizer from the edge.
    edge=bytes(24+int(x,16) for x in '029185b6347a')
    stabilizer=set()
    for p,c in group_actions():
        if bytes(c[edge[p[i]-24]] for i in range(24,36))!=edge:continue
        inv=bytes(p.index(i) for i in identity)
        stabilizer.add(tuple(moves.index(step(inv,step(m,p))) for m in moves))
    assert len(stabilizer)==2
    paired={tuple(sorted({(g[a],g[b]) for g in stabilizer})) for a,b in prices}
    assert len(paired)==96 and all(len(pair)==2 and prices[pair[0]]==prices[pair[1]] for pair in paired)
    sums=sorted((sum(prices[k] for k in pair) for pair in paired),reverse=True)
    assert sum(sums[:22])<need<=sum(sums[:23])
    print('stabilizer-closed adaptive',46,'margin',sum(sums[:23])-need)
    totals=[]
    for j in [1,3,9,11]:
        orbit={(g[0],g[j]) for g in actions}
        capacity=sum(prices[k] for k in orbit)
        totals.append(capacity)
        print('orbit',name((0,j)),'gross',gross[len(totals)-1],'net',capacity,'gap',need-capacity)
    assert totals==[279403755162084,265112243015722,276606688660880,266706680418912]
    assert max(totals)<need
    print("49-entry switched maximum",(49*max(totals)-48*need)//(max(totals)-max(totals[1::2])))
    best={(g[0],g[1]) for g in actions}
    for x in prices.keys()-best:
        margins=[sum(prices[g.index(a),g.index(b)] for a,b in best|{x})-need for g in actions]
        assert min(margins)>=0
    print('all',len(prices)-48,'single additions to 01 pass, minimum margin',
          min(prices[k] for k in prices.keys()-best)+totals[0]-need)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    audit(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_suffix('.txt'))
