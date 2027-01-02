"""Exact optimistic hole bound from fixed-sector owner capacities.

Each target has one A owner and one B owner. Capacities are upper bounds on
how many targets each owner can certify, not actual witness sets. Requires
regular incidence (each owner has g targets) on each of m owners per side.
Only positive-capacity owners and their pair incidences need be explicit.
"""
from collections import deque
from itertools import product
from random import Random


class Flow:
    def __init__(self,n):
        self.adj=[[] for _ in range(n)]

    def add(self,u,v,c):
        if c<0: raise ValueError('negative capacity')
        a=[v,c,len(self.adj[v])]; b=[u,0,len(self.adj[u])]
        self.adj[u].append(a); self.adj[v].append(b)

    def solve(self,s,t):
        total=0
        while True:
            level=[-1]*len(self.adj);level[s]=0;q=deque([s])
            while q:
                u=q.popleft()
                for v,c,_ in self.adj[u]:
                    if c and level[v]<0:level[v]=level[u]+1;q.append(v)
            if level[t]<0:
                return total,{i for i,l in enumerate(level) if l>=0}
            pos=[0]*len(self.adj)
            # Iterative DFS avoids Python's recursion limit on long
            # alternating residual paths in large active inventories.
            def send():
                nodes=[s]; edges=[]; limits=[sum(e[1] for e in self.adj[s])]
                while nodes:
                    u=nodes[-1]
                    if u==t:
                        z=limits[-1]
                        for v,i in edges:
                            e=self.adj[v][i]
                            e[1]-=z;self.adj[e[0]][e[2]][1]+=z
                        return z
                    while pos[u]<len(self.adj[u]):
                        v,c,_=self.adj[u][pos[u]]
                        if c and level[v]==level[u]+1:break
                        pos[u]+=1
                    if pos[u]==len(self.adj[u]):
                        nodes.pop();limits.pop()
                        if edges:
                            parent,_=edges.pop();pos[parent]+=1
                    else:
                        v,c,_=self.adj[u][pos[u]]
                        edges.append((u,pos[u]));nodes.append(v)
                        limits.append(min(limits[-1],c))
                return 0
            while True:
                z=send()
                if not z:break
                total+=z



def bound(m,g,a,b,inc):
    """Return maximum unavoidable holes and a compact maximizing cut.

    a,b map positive-capacity owner IDs to capacities <=g. inc maps active
    (A,B) pairs to multiplicities. All absent incidences are zero. Unlisted
    owners have zero capacity and are always included in the cut.
    """
    if m<1 or g<1 or len(a)>m or len(b)>m:raise ValueError('dimensions')
    if any(not 0<v<=g for v in [*a.values(),*b.values()]):raise ValueError('capacity')
    rows={i:0 for i in a};cols={j:0 for j in b}
    for (i,j),v in inc.items():
        if i not in a or j not in b or v<=0:raise ValueError('incidence')
        rows[i]+=v;cols[j]+=v
    if any(v>g for v in [*rows.values(),*cols.values()]):raise ValueError('degree')
    e=sum(inc.values());constant=m*g-len(a)*g-len(b)*g+e
    if constant<0:raise ValueError('inconsistent regular incidence')
    ai={i:k+2 for k,i in enumerate(a)}
    bi={j:k+2+len(a) for k,j in enumerate(b)}
    s,t=0,1;f=Flow(2+len(a)+len(b))
    # For included active owners x,y the deficiency is
    # constant + sum_i (g-a_i)x_i + sum_j(g-col_j-b_j)y_j
    #          - sum_ij inc_ij x_i(1-y_j).
    weights={ai[i]:g-a[i] for i in a}
    weights.update({bi[j]:g-cols[j]-b[j] for j in b})
    for v,w in weights.items():
        if w>0:f.add(s,v,w)
        elif w<0:f.add(v,t,-w)
    for (i,j),v in inc.items():f.add(ai[i],bi[j],v)
    flow,reach=f.solve(s,t)
    value=constant+sum(max(0,w) for w in weights.values())-flow
    ia={i for i,v in ai.items() if v in reach}
    ib={j for j,v in bi.items() if v in reach}
    # Re-evaluate the cut without relying on residual network arithmetic.
    induced=(m-len(a))*(g)  # all zero A owners, before removing excluded B
    induced-=sum(g-cols[j] for j in b if j not in ib)
    induced+=sum(g-rows[i] for i in ia)
    induced+=sum(v for (i,j),v in inc.items() if i in ia and j in ib)
    check=induced-sum(a[i] for i in ia)-sum(b[j] for j in ib)
    if check!=value or value<0:raise AssertionError((check,value))
    return value,dict(included_active_A=sorted(ia),included_active_B=sorted(ib),
                      zero_A=m-len(a),zero_B=m-len(b),joint_targets=induced,
                      capacity=sum(a[i] for i in ia)+sum(b[j] for j in ib))


def self_test(trials=1000):
    rng=Random(230032)
    for _ in range(trials):
        m=rng.randrange(1,7);g=rng.randrange(1,9)
        mat=[[0]*m for _ in range(m)]
        for k in range(g):
            p=list(range(m));rng.shuffle(p)
            for i,j in enumerate(p):mat[i][j]+=1
        a={i:v for i in range(m) if (v:=rng.randrange(g+1))}
        b={j:v for j in range(m) if (v:=rng.randrange(g+1))}
        inc={(i,j):mat[i][j] for i in a for j in b if mat[i][j]}
        got,_=bound(m,g,a,b,inc)
        best=0
        for x in product((0,1),repeat=m):
            for y in product((0,1),repeat=m):
                v=sum(mat[i][j]*x[i]*y[j] for i in range(m) for j in range(m))
                v-=sum(a.get(i,0)*x[i]+b.get(i,0)*y[i] for i in range(m))
                best=max(best,v)
        if got!=best:raise AssertionError((got,best,mat,a,b))
    return trials

if __name__=='__main__':
    print('Passed',self_test(),'exhaustive small regular-incidence controls')
