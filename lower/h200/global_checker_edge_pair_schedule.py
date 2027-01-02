"""Preflight an adjacent free-trit pair with fixed surrounding runs."""
from math import prod

def schedules(ends,pools,sides,prices,trits,active,limit=40_000):
    choices=[]
    for s,cap in zip(sides,prices):
        choices.append({t:tuple(r for (d,u),rs in pools[s].items()
                                  if u==t and d<=cap for r in rs)
                        for t in range(81)})
    choices=[{t:rs for t,rs in row.items() if rs} for row in choices]
    results=[]
    for j in range(len(sides)-1):
        free={j,j+1}
        n=prod(len(choices[i]) for i in free)
        raw=prod(sum(map(len,choices[i].values())) if i in free else len(choices[i][trits[i]])
                 for i in range(len(sides)))
        work=prod(sum(map(len,choices[i].values())) if i in free else len(choices[i][trits[i]])
                  for i,s in enumerate(sides) if s==active)
        work*=prod(len(choices[i]) for i in free if sides[i]!=active)
        results.append((j,n,raw,work))
    eligible=[r for r in results if r[3]<=limit]
    if not eligible:return None,results
    j,n,raw,work=max(eligible,key=lambda r:(r[1],-r[3],-r[0]))
    candidates=[]
    for a in choices[j]:
        for b in choices[j+1]:
            ts=trits[:];ts[j:j+2]=a,b
            candidates.append((ts,[row[t] for row,t in zip(choices,ts)]))
    # Edge actions of opposite-board trits have unique ordered products.
    edge=[[bytes(i-24 for i in t[24:36]) for t in e.trit] for e in ends]
    assert len({bytes(edge[sides[j]][a][i] for i in edge[sides[j+1]][b])
                for a in choices[j] for b in choices[j+1]})==n
    return (j,candidates,raw,work),results
