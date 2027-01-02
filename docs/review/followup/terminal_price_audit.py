"""Check the priced projection against independent full-word and unpriced counts."""
from pathlib import Path
from operator import itemgetter
from collections import Counter
import csv, hashlib
base=Path(__file__).resolve().parent
data=(base.parent/'upper-here/model.txt').read_bytes()
assert hashlib.sha256(data).hexdigest()=='31c9df5884d71c1f0b60ca9f50c89b13772ed07f8e23a92fd9cc458f662b465e'
rows=[tuple(map(int,l.split())) for l in data.splitlines()]
M=rows[:16];A,B,sites=rows[28:31];targets=rows[607:]
sel=itemgetter(*sites)
goals=[sel(g) for g in rows[16:28]]
acts=[itemgetter(*(sites.index(p[i]) for i in sites)) for p in M]
opp={}
for i in range(8):
    j,=[j for j in range(8) if i!=j and all(M[i][M[j][k]]==M[j][M[i][k]] for k in range(60))]
    opp[i]=j
    assert (i in A)!=(j in A)
price={(r[0],int(r[1]),int(r[2])):list(map(int,r[3:])) for r in list(csv.reader(open(base/'terminal-prices-12.csv')))[1:]}
old={(r[0],int(r[1])):list(map(int,r[4:])) for r in list(csv.reader(open(base/'terminal-12.csv')))[1:]}
assert len(price)==432 and len(old)==36
for name,board in [('A',A),('B',B)]:
    mass=[0]*24
    for i in range(18):
        for d in range(12):
            mass=[n+m for n,m in zip(mass,price[name,i,d])]
        assert mass==old[name,i]
    heads=[Counter() for _ in range(5)]
    def visit(x,d,last,pen):
        if last not in board and (pen not in board or opp[last]!=pen):heads[d][x]+=1
        if d==4:return
        for j,act in enumerate(acts):
            b=j%8
            if last==b or (last>b and opp[last]==b):continue
            visit(act(x),d+1,b,last)
    for g in goals:visit(g,0,-1,-1)
    # Direct full 60-site BFS. Count preimages using explicit inverses.
    frontier={tuple(range(60))}
    seen=set()
    for d in range(5):
        assert len(frontier)==[1,8,48,288,1728][d]
        undo=[itemgetter(*(sites.index(p.index(i)) for i in sites)) for p in frontier]
        for j,z in enumerate(targets):
            cnt=Counter(f(z) for f in undo)
            for i in range(5):
                assert price[name,i,d][j]==sum(n*heads[i][x] for x,n in cnt.items())
        if d<4:
            seen.update(frontier)
            frontier={tuple(p[j] for j in M[m]) for p in frontier for f in board for m in [f,f+8]}-seen
print('PASS all 864 unpriced orbit totals and 1,200 direct small cases')
volume=1019744590233600000
for D in (21,23):
    for k in range(13,18):
        total=[sum(v[j] for (board,n,d),v in price.items() if n<=k and n+d<=D) for j in range(24)]
        high=max(total)
        print(D,k,high,'at slice',total.index(high),'share',high/volume,'outside',max(0,volume-high))
        if (D,k)==(21,16):
            assert high==447531290168902588
            with open(base/'terminal-residual-21.csv','w') as out:
                t=csv.writer(out,lineterminator='\n')
                t.writerow(['slice','max_head_through_16_states','min_outside'])
                t.writerows((i,n,volume-n) for i,n in enumerate(total))
