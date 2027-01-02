"""Total route capacity at the selected edge and inactive palette."""
from global_checker_all_stripes import *
from global_checker_rectangle_membership import btrits
from global_checker_cells import HIST
from pathlib import Path
from itertools import product
from functools import cache

def run(path):
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
    rows=shell()
    hist={}
    for j in range(81):
        x=mul(mul(flip,play(identity,trits(j))),flip)
        cumul=[sum((r>>(160+81*d+j))&1 for r in rows) for d in range(11)]+[11520]
        hist[edge(x)]=tuple(a-b for a,b in zip(cumul,[0]+cumul))
    require(len(hist)==81 and list(map(sum,zip(*hist.values())))==HIST,'B distances')
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    mask={v%(1<<48):v>>160 for v in rows}
    rank={edge(play(identity,trits(i))):i for i in range(81)}
    et=[edge(mul(mul(flip,play(identity,trits(i))),flip)) for i in range(81)]
    trimmed={}
    for g in B:
        turns=[mul(mul(flip,moves[h]),flip) for h in (g,g+8)]
        index=[tuple(rank[mul(edge(play(identity,trits(i))),edge(t))] for t in turns) for i in range(81)]
        # No minimum-cost ending may contain the opposite B face.
        acc=[[0]*12 for _ in range(81)]
        ids=[(mask[code(p)],*(mask[code(mul(p,t))] for t in turns)) for p in bank(A)]
        cols=[(i,j,k) for i,(j,k) in enumerate(index)]
        for a,b,c in ids:
            for i,j,k in cols:
                d=next(d for d in range(12) if d==11 or a>>(81*d+i)&1)
                if d and ((b>>(81*(d-1)+j))|(c>>(81*(d-1)+k)))&1:continue
                acc[i][d]+=1
        trimmed[g]={et[i]:tuple(v) for i,v in enumerate(acc)}
    if '--audit' in sys.argv:
        from global_checker_cells import transitions
        co=transitions(range(24),B)
        ed=transitions(range(24,36),B)
        states=[identity[24:36]]
        for k,row in enumerate(ed):
            for h,v in enumerate(row):
                if v==len(states):
                    m=moves[B[h//2]+8*(h%2)]
                    states.append(bytes(states[k][i-24] for i in m[24:36]))
        require(len(states)==81,'edge rank')
        dist=bytearray(933120)
        dist[0]=1
        queue=[0]
        for n in queue:
            i,j=divmod(n,81)
            for a,b in zip(co[i],ed[j]):
                y=a*81+b
                if not dist[y]:
                    dist[y]=dist[n]+1
                    queue.append(y)
        require(len(queue)==933120,'B traversal')
        for j,t in enumerate(states):
            e=bytes(i-24 for i in t)
            require(Counter(d-1 for d in dist[j::81])==Counter(dict(enumerate(hist[e]))),'all')
            for l,g in enumerate(B):
                col=[0]*12
                a,b=ed[j][l*2:l*2+2]
                for i,row in enumerate(co):
                    d=dist[i*81+j]
                    if dist[row[l*2]*81+a]>=d and dist[row[l*2+1]*81+b]>=d:col[d-1]+=1
                require(tuple(col)==trimmed[g][e],'seam histogram')
        print('all 81 full and 324 trimmed profiles agree')
    @cache
    def conv(a,b):
        out=[0]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b):out[i+j]+=x*y
        return tuple(out)
    totals=Counter()
    upper=0
    seen=set()
    for line in Path(path).read_text().splitlines():
        D,j,n,s=line.split()
        w=tuple(int(c,16) for c in s)
        head=w[:int(n)]
        runs=[[]];turns=[]
        for m in w[int(n):]:
            if m%8 in A:
                turns.append(m)
                runs.append([])
            else:runs[-1].append(m)
        require(len(turns)==3,'arity')
        offsets=[edge(play(identity,v)) for v in runs]
        choices=[];faces=[]
        for m in turns:
            g,=[b for b in B if mul(moves[m],moves[b])==mul(moves[b],moves[m])]
            faces.append(g)
            choices.append([edge(identity),edge(moves[g]),edge(moves[g+8])])
        for shift in product(*choices):
            edges=list(offsets)
            for i,t in enumerate(shift):
                edges[i]=mul(edges[i],t)
                edges[i+1]=mul(inv(t),edges[i+1])
            k=(j,head,tuple(turns),tuple(edges))
            if k in seen:continue
            seen.add(k)
            a,b,c,d=[hist[t] for t in edges]
            left,right=conv(a,b),conv(c,d)
            limit=20-len(head)
            x,y,z=[trimmed[g][e] for g,e in zip(faces,edges)]
            upper+=sum(conv(conv(x,y),conv(z,d))[:limit+1])
            for i in range(limit+1):
                totals[i]+=left[i]*sum(right[:limit-i+1])
    print('trimmed',upper,upper/(369600*11520))
    print(len(seen),sum(totals.values()),369600*11520,dict(sorted(totals.items())))
if __name__=='__main__':run(sys.argv[1])
