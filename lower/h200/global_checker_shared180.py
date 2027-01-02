"""Exact edge-only alternating checkerboard test, including empty runs."""
import json, sys
from hashlib import sha256
from collections import defaultdict
from global_checker_rectangle_membership import trits,btrits,inv
from model import identity,play,rotations,require,moves,solved
from pathlib import Path

def edge(p):
    return bytes(v-24 for v in p[24:36])

def compose(x,y):
    return y.translate(x+bytes(244))

def actions(f):
    group=[edge(play(identity,f(i))) for i in range(81)]
    require(len(set(group))==81,'distinct')
    for i,p in enumerate(group):
        for k,m in enumerate(f(40)):
            j=i+(1 if i//3**k%3<2 else -2)*3**k
            require(compose(p,edge(moves[m]))==group[j],'closure')
    return group

def test(path):
    raw=Path(path).read_bytes()
    require(sha256(raw).hexdigest()=='d6ce308a992d186e42bc0160421d86bff47e99d9c1415ec8bce9da2dff261466','benchmark')
    d=json.loads(raw)
    groups={k:[edge(solved[:24]+bytes.fromhex(v)) for v in rows] for k,rows in d['groups'].items()}
    require(all(len(set(v))==1 and len(v)==4 for v in groups.values()),'panel')
    require(edge(solved)==bytes(range(12)) and groups['closure'][0]==edge(solved[:24]+bytes.fromhex(d['control'])),'frame')
    g=[actions(trits),actions(btrits)]
    for r in map(edge,rotations):
        for side in g:
            require({compose(compose(inv(r),p),r) for p in side}==set(side),'rotation')
    layouts={}
    for i in range(2):
        left=defaultdict(list)
        for a,x in enumerate(g[i]):
            for b,y in enumerate(g[1-i]):
                left[compose(x,y)].append((a,b))
        for name,targets in list(groups.items())+[('control',[compose(g[i][12],g[1-i][35])])]:
            tails=[(compose(targets[0],inv(edge(r))),(j,)) for j,r in enumerate(rotations)]
            for n in (3,4):
                # Reverse walk, starting afresh because the last side depends on n.
                hits=[]
                def visit(x,t,k):
                    if k==2:
                        hits.extend(ab+t for ab in left.get(x,()))
                        return
                    for j,p in enumerate(back[(i+k-1)%2]):
                        visit(compose(x,p),(j,)+t,k-1)
                back=[[inv(p) for p in side] for side in g]
                for x,t in tails:visit(x,t,n)
                for h in hits:
                    s=bytes(range(12))
                    for k,j in enumerate(h[:-1]):s=compose(s,g[(i+k)%2][j])
                    require(compose(s,edge(rotations[h[-1]]))==targets[0],'replay')
                if name=='control':
                    require((12,35)+(0,)*(n-1) in hits,'planted')
                    break
                print(name,'AB'[i],n,len(hits),hits[:2],flush=True)
                if i==0 or n==3:require(not hits,'unexpected alignment')
                else:layouts[name]=hits
    return layouts

if __name__=='__main__':test(sys.argv[1])
