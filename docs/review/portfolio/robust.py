"""Compute the action correlations needed for joint zero- and one-arrival exceptions."""
from pairs import *
W=[bytes(range(60)),*moves,*pairs]
assert len(set(p[:36] for p in W))==225
def inverse(p):return bytes(p.index(i) for i in range(len(p)))
def conj(g,i):return W.index(act(inverse(g),act(W[i],g)))
H={p for p,c in G if p[sites[0][0]] in sites[0]}
classes={};sizes=[]
for i in range(len(W)):
    if i not in classes:
        orb={conj(g,i) for g in H}
        assert not orb.intersection(classes)
        for j in orb:classes[j]=len(sizes)
        sizes.append(len(orb))
mirror=[-1]*len(sizes)
for i in range(len(W)):
    a=classes[i];b=classes[conj(sw,i)]
    assert mirror[a] in (-1,b)
    mirror[a]=b
assert all(mirror[b]==a and sizes[a]==sizes[b] for a,b in enumerate(mirror))
def graph():
    with open('incidence.txt','w') as f:
        print(len(sizes),*sizes,*mirror,file=f)
        for i,o in enumerate(o0):
            print(len(o),*(oid0[idx(P[o[0]],local(p,0,0))] for p in W),file=f)
        print(*(classes[i] for i in range(225)),file=f)
def verify(sel):
    costs=[];force=[]
    for oid,ms in [(oid0,M[0]),(oid1,M[1])]:
        near={x for x,k in enumerate(oid) if k in sel}
        hits=defaultdict(list)
        for i,m in enumerate(ms):
            for x in near:hits[m[x]].append(i^8)
        for k,(i,j) in enumerate(pairs.values(),16):
            for x in near:hits[ms[i^8][ms[j^8][x]]].append(k)
        one=Counter(v[0] for x,v in hits.items() if len(v)==1 and x not in near)
        force.append(one)
        far=15400-len(set(hits)|near)
        costs.append((len(near),far,sum(one.values())))
    assert costs[0]==costs[1]
    u,f,g=costs[0]
    both=sum(n*force[1][w] for w,n in force[0].items())
    n21=u*(30800-u);n23=f*f+2*f*g+both
    return dict(chosen=sorted(sel),representatives=[P[o0[i][0]].hex() for i in sorted(sel)],seeds=u,far=f,unique=g,both=both,unnamed21=n21,unnamed23=n23,named21=576*n21,named23=576*n23,percent=100*(n21+n23)/15400**2)
if __name__=='__main__':
    graph();print('orbit sizes',sizes);print('original',verify(select))
