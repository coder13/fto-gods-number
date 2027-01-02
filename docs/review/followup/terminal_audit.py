"""Check the terminal DP via explicit canonical words and calculate upper bounds."""
from pathlib import Path
from operator import itemgetter
from collections import Counter
from hashlib import sha256
import csv
base=Path(__file__).resolve().parent
data=(base.parent/'upper-here/model.txt').read_bytes()
assert sha256(data).hexdigest()=='31c9df5884d71c1f0b60ca9f50c89b13772ed07f8e23a92fd9cc458f662b465e'
rows=[tuple(map(int,l.split())) for l in data.splitlines()]
M=rows[:16];A,B,sites=rows[28:31];targets=rows[607:]
assert len(targets)==24
sel=itemgetter(*sites)
goals=[sel(g) for g in rows[16:28]]
acts=[itemgetter(*(sites.index(p[i]) for i in sites)) for p in M]
opp={}
for i in range(8):
    j,=[j for j in range(8) if i!=j and all(M[i][M[j][k]]==M[j][M[i][k]] for k in range(60))]
    opp[i]=j
    assert (i in A)!=(j in A)
K=4
H=933120
bases=369600*239500800
volume=bases*11520
for frames in [1,12]:
 table={(r[0],int(r[1])):list(map(int,r[2:])) for r in list(csv.reader(open(base/f'terminal-{frames}.csv')))[1:]}
 assert len(table)==36
 for name,board in [('A',A),('B',B)]:
    lookup={};weight=[]
    def index(x):
        if x not in lookup:
            q=[x];k=len(weight);lookup[x]=k
            for y in q:
                for a in board:
                    t=acts[a](y)
                    if t not in lookup:
                        lookup[t]=k;q.append(t)
                    else:assert lookup[t]==k
            assert H%len(q)==0
            weight.append(H//len(q))
        return lookup[x]
    out=[Counter() for _ in range(K+1)]
    def visit(x,d,last,pen):
        if last not in board and (pen not in board or opp[last]!=pen):out[d][x]+=1
        if d==K:return
        for j,act in enumerate(acts):
            b=j%8
            if last==b or (last>b and opp[last]==b):continue
            visit(act(x),d+1,b,last)
    for g in goals[:frames]:visit(g,0,-1,-1)
    total=Counter()
    for d,heads in enumerate(out):
        for x,n in heads.items():
            j=index(x)
            total[j]+=n*weight[j]
        assert table[name,d]==[max(heads.values()),max(total.values())]+[total[index(t)] for t in targets]
 print('PASS direct lexicographic heads through',K,'both tails, 24 targets, goals',frames)
 def upper(boards,n,cost=None):
    counts=[0]*24
    for i in range(n+1):
        for b in boards:
            peak,_,*cols=table[b,i]
            if i:cols=[a-c for a,c in zip(cols,table[b,i-1][2:])]
            assert min(cols)>=0
            if cost is not None:
                # For each tail action and named target, a unique source palette.
                # One-board words can be reduced to avoid consecutive identical faces.
                keys=min(H,1+sum(8*6**j for j in range(cost-i)))
                cols=[min(a,peak*keys) for a in cols]
            counts=[a+c for a,c in zip(counts,cols)]
    return max(counts)
 for b,n,cost in [('A',11,None),('A',12,None),('A',15,None),('AB',14,None),('AB',15,None),('AB',16,21),('AB',17,21),('A',17,21),('AB',15,23)]:
    u=upper(b,n,cost)
    print(frames,b,n,cost,u,'/bases',u/bases,'/states',u/volume)
 if frames==1:assert upper('A',12)<bases and upper('AB',15)<volume
 if frames==12:assert upper('AB',16,21)<volume
