"""Cross-check by explicit words on each side of the insertion and reverse target walks."""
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
K=4;hsize=933120
counts=[[0]*24 for i in range(K+1)]
for board in [A,B]:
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
            assert hsize%len(q)==0
            weight.append(hsize//len(q))
        return lookup[x]
    def walk(starts):
        out=[Counter() for _ in range(K+1)]
        def visit(x,d,last,pen):
            if last not in board and (pen not in board or opp[last]!=pen):out[d][index(x)]+=1
            if d==K:return
            for j,act in enumerate(acts):
                b=j%8
                if last==b or (last>b and opp[last]==b):continue
                visit(act(x),d+1,b,last)
        for x in starts:visit(x,0,-1,-1)
        return out
    L=walk(goals)
    for k,t in enumerate(targets):
        R=walk([t])
        for i,l in enumerate(L):
            for j,r in enumerate(R[:K-i+1]):
                counts[i+j][k]+=sum(n*weight[a]*l[a] for a,n in r.items())
table=list(csv.reader(open(base/'inserted_axes.csv')))[1:]
acc=[0]*24
for i,c in enumerate(counts):
    acc=[u+v for u,v in zip(acc,c)]
    assert acc==list(map(int,table[i][3:]))
print('PASS explicit lexicographic words, inverse-side joins, both boards, 24 targets, 12 frames, outer costs 0 to',K)
for d in [10,11,12,13,14]:
    row=table[d];z=max(map(int,row[3:]))
    print('Outer cap',d,'selected max',z,'fraction',z/1019744590233600000,'all-assignment max',row[2])
import json
regular=[1,16,208]
for j in range(3,14):regular.append(12*(regular[-1]+regular[-2]))
near=[1,8]+[6*regular[d-1] for d in range(2,14)]
long_cap=2*hsize*sum(near[i]*near[j] for i in range(14) for j in range(14-i))
data=json.loads((base.parent/'global-here/results.json').read_text())
volume=data['universe']
print('Long run global upper count modulo rotations',long_cap,'share',long_cap/volume)
for r in data['rows']:
    if (r['turns'],r['runs']) in [(21,8),(23,5)]:
        required=volume-long_cap-r['counts']['slide']
        print('Neither grammar, budget',r['turns'],'runs at most',r['runs'],'minimum outside both',required,'share',required/volume)
named=list(csv.DictReader(open(base.parent/'upper-here/selected.csv')))
v=1019744590233600000
counts=[]
for r in named:
    if r['runs']!='8' or int(r['selected_index'])<0:continue
    i=int(r['selected_index']);u=int(r['upper_tuples'])
    assert u%288==0 and int(r['population'])==v*288
    counts.append((u//288+int(table[13][3+i]),i))
assert len(counts)==24
print('Selected max joint upper',max(counts),'minimum outside both',v-max(counts)[0],'share',(v-max(counts)[0])/v)
