"""Conditional extension of the supplied weighted test at one edge representative.
The pure checkerboard term is a premise, not recomputed by this script.
"""
from collections import defaultdict,Counter
from itertools import product
from check import cpp,TemporaryDirectory
from scan import ORDER,M,A,project,moves,play,identity,step,require
from model import group_actions,solved,rotations,undo
from structure import blocks

EDGE='018945ba2376'
REQUIRED=1251790848000000
BASE=1220956409839306
GENS=('36b13eb','43c24bc','37b03fb','46c14ec','34b53cb','63e26be')


def counts(exe):
    x=solved[:24]+bytes(24+int(z,16) for z in EDGE)+solved[36:]
    def encoded(v):
        return bytes(ORDER.index(v[i]) for i in ORDER[:12])
    p,c=next((p,c) for p,c in group_actions()
             if step(c,step(solved,p))==solved and p[36] not in ORDER[12:24])
    require({step(moves[j],p) for j in A}==
            {step(p,moves[j]) for j in range(8) if j not in A} or
            all(any(step(moves[j],p)==step(p,moves[k]) for k in range(16) if k%8 not in A)
                for j in A),'side exchange')
    y=step(c,step(x,p))
    data=b''.join(s[:12] for s in M+[project(r) for r in rotations])+encoded(x)+encoded(y)
    result=[]
    for l in exe(data,'stress'):
        j,u,v=map(int,l.split())
        require(j==len(result),'row order')
        result.append((u,v))
    require(len(result)==16,'length')
    return result


def one_use():
    # Exactly one charged token. Its effect on the trit coordinate is
    # a translation, so all possible effects have this same maximum.
    blank=(0,0,0,0)
    dp=[Counter() for _ in range(15)]
    dp[0][blank,False,-1]=1
    cumulative=Counter()
    maximum=[]
    for d,values in enumerate(dp):
        for (t,used,prev),mass in values.items():
            if used:cumulative[t]+=mass
            elif d+7<=14:dp[d+7][t,True,-1]+=mass
            if d==14:continue
            for j in range(4):
                if prev==j:continue
                for shift in (1,2):
                    y=list(t);y[j]=(y[j]+shift)%3
                    dp[d+1][tuple(y),used,j]+=mass
        maximum.append(max(cumulative.values(),default=0))
    return maximum


def extra(generators):
    # Each later token is charged the full literal cost. Repeated single
    # faces within an A segment shorten. No pruning across a token boundary.
    charge=[]
    for word in generators:
        w=[int(z,16) for z in word]
        for u in (w,undo(w)):
            e=blocks(play(identity,u))[1]
            require(len(u)==7 and all(e[j]//3==j//3 and
                   (e[j]-e[j-j%3])%3==j%3 for j in range(12)),'trits')
            charge.append(tuple(i%3 for i in e[::3]))
    counts=[defaultdict(int) for _ in range(24)]
    counts[0][((0,0,0,0),-1,False)]=1
    seen=Counter()
    maxima=[]
    for d,q in enumerate(counts):
        for (trit,prev,used),n in q.items():
            if used:seen[trit]+=n
            if d<23:
                for k in range(4):
                    if k==prev:continue
                    for shift in (1,2):
                        t=list(trit);t[k]=(t[k]+shift)%3
                        counts[d+1][(tuple(t),k,used)]+=n
            if d+7<=23:
                for delta in charge:
                    t=tuple((x+y)%3 for x,y in zip(trit,delta))
                    counts[d+7][(t,-1,True)]+=n
        maxima.append(max(seen.values(),default=0))
    return maxima


if __name__=='__main__':
    with TemporaryDirectory() as tmp:
        uv=counts(cpp(tmp,'edge'))
    print('suffix counts',uv)
    require(not any(u+v for u,v in uv[:9]),'third use possible')
    for tri in product(range(4),repeat=3):
        wt=1+sum(tri[j]==tri[k] for j in range(3) for k in range(j))-tri.count(0)
        require(0<=wt<=4,'weight range')
    require(REQUIRED*44==11520*369600**2*35,'weight denominator')
    single=one_use()
    cap=sum((u+v)*single[23-j] for j,(u,v) in enumerate(uv) if j>=9)
    # Two tokens cost at least 14. Only suffix length 9 is still possible.
    general=15*cap+15**2*sum(uv[9])
    require(cap==500997953856 and BASE+4*general<REQUIRED,'fifteen-token ceiling')
    print('one-use maxima',single,'per token',cap,'fifteen-token deficit',
          REQUIRED-BASE-4*general)
    for words in (GENS[:1],GENS[:2],GENS[:3],GENS[:4],GENS[:5],GENS):
        maxes=extra(words)
        n=sum((u+v)*maxes[23-j] for j,(u,v) in enumerate(uv))
        print(len(words),'macros plus inverses. Cost 8-12',maxes[8:13],'unweighted cap',n,
              'remaining weight per triple',REQUIRED-BASE-4*n)
    require(n==5517153897648 and BASE+4*n<REQUIRED,'six-generator deficit')
