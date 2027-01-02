"""Small edge-exact trit variation at fixed per-run price ceilings."""
from math import prod

def multiply(p,q):return bytes(p[i] for i in q)
def inverse(p):return bytes(p.index(i) for i in range(len(p)))

def schedules(ends,pools,sides,prices,trits,goal,target,active,limit=20_000):
    edge=[[bytes(i-24 for i in t[24:36]) for t in e.trit] for e in ends]
    one=bytes(range(12))
    def chain(ts,lo=0,hi=None):
        p=one
        for s,t in zip(sides[lo:hi],ts[lo:hi]):p=multiply(p,edge[s][t])
        return p
    desired=bytes(goal[24:36].index(v) for v in target[24:36])
    choices=[{t:[r for (d,u),rs in pools[s].items() if u==t and d<=cap for r in rs]
              for t in range(81)}
             for s,cap in zip(sides,prices)]
    choices=[{t:rs for t,rs in row.items() if rs} for row in choices]
    results=[]
    for j in range(len(sides)-2):
        a,b=sides[j+1:j+3]
        pairs={multiply(edge[a][u],edge[b][v]):(u,v)
               for u in choices[j+1] for v in choices[j+2]}
        assert len(pairs)==len(choices[j+1])*len(choices[j+2])
        candidates=[]
        for t in choices[j]:
            trial=trits[:];trial[j]=t
            prefix=multiply(chain(trial,0,j),edge[sides[j]][t])
            suffix=chain(trial,j+3)
            need=multiply(multiply(inverse(prefix),desired),inverse(suffix))
            pair=pairs.get(need)
            if pair is None:continue
            trial[j+1:j+3]=pair
            assert chain(trial)==desired
            rs=[row[u] for row,u in zip(choices,trial)]
            candidates.append((trial,rs))
        raw=sum(prod(map(len,rs)) for _,rs in candidates)
        work=sum(prod(len(rs[i]) for i,s in enumerate(sides) if s==active)
                 for _,rs in candidates)
        results.append((j,candidates,raw,work))
    eligible=[r for r in results if r[2]<=limit and r[3]<=limit]
    if not eligible:return None,results
    # Maximize the number of edge-compatible schedules, then minimize work.
    best=max(eligible,key=lambda r:(len(r[1]),-r[2],-r[3],-r[0]))
    return best,results
