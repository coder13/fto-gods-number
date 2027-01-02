"""Exact symmetry orientation of the middle turn of a 23-turn solution."""
from collections import defaultdict
from operator import itemgetter
from io import StringIO
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from model import group_actions,moves,step,identity,require,seconds,stabilizer,play
from pair_minimum import write_actions
from prefix23 import checked,words
from run import ways

HERE=Path(__file__).resolve().parent
STILL=tuple(i for i in range(24,36) if moves[0][i]==i)


def tables():
    actions=defaultdict(dict)
    for p,c in group_actions():
        inv=bytes(p.index(i) for i in identity)
        r=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        require(all(r[i^8]==r[i]^8 for i in range(16)),'turn inverse')
        actions[p,r][c.index(24)-24]=tuple(i-24 for i in c[24:36])
    require(len(actions)==48 and all(len(d)==12 for d in actions.values()),'group projection')
    data=[]
    for (p,r),d in actions.items():
        data.append([i-24 for i in p[24:36]])
        data.extend(d[i] for i in range(12))
        data.append(r)
    data.extend([j-24 for j in m[24:36]] for m in moves)
    opposite=[next(j for j in range(8) if i!=j and step(moves[i],moves[j])==step(moves[j],moves[i])) for i in range(8)]
    order=sorted(set(min(i,j) for i,j in enumerate(opposite)))
    data.extend([opposite,[order.index(min(i,j)) for i,j in enumerate(opposite)],[j-24 for j in STILL]])
    return ''.join(' '.join(map(str,row))+'\n' for row in data)


def orientation_scores():
    # Reference orientation uses all 576 actions without the C++ normalization.
    raw=[[] for _ in range(16)]
    for p,c in group_actions():
        inv=bytes(p.index(i) for i in identity)
        m=moves.index(step(p,step(moves[0],inv)))
        pull=itemgetter(*(p[j] for j in STILL))
        raw[m].append((pull,c+bytes(196)))
    require(all(len(x)==36 for x in raw),'move transitivity')
    def scores(x):
        return [min(bytes(get(x)).translate(c) for get,c in row) for row in raw]
    return scores


def validate(result):
    scores=orientation_scores()
    x=play(identity,(0,3,4,9,15,14,3,7,2,8,11))
    v=scores(x)
    for m in range(16):
        y=scores(step(x,moves[m]))
        require(y[m]==v[m] and y[m^8]==v[m^8],'edge update')
    for p,c in group_actions():
        inv=bytes(p.index(i) for i in identity)
        t=[moves.index(step(inv,step(m,p))) for m in moves]
        y=scores(step(c,step(x,p)))
        require(all(y[t[m]]==v[m] for m in range(16)),'edge invariance')

    # Check the orbit-DP tie count by a direct short-word enumeration.
    # Compute a score once per physical symmetry class of site actions.
    grp=stabilizer('-')[0]
    relabel=[(p,bytes(p.index(i) for i in identity)) for p,_ in grp]
    short={int(d):int(t) for tag,d,t in map(str.split,result.splitlines()[:-1]) if tag=='short'}
    for d in range(1,5):
        perms={play(identity,w) for w in words(d)}
        require(len(perms)==ways(-1,d),'normal collisions')
        n=0
        while perms:
            x=next(iter(perms))
            orbit={step(inv,step(x,p)) for p,inv in relabel}
            require(orbit<=perms,'short orbit partition')
            perms-=orbit
            y=scores(x)
            n+=len(orbit)*sum(y[i]==y[i+8] for i in range(8))
        require(short[d]==n,'short tie comparison')
    print('direct short word and equivariance checks passed')


def main():
    with TemporaryDirectory() as tmp:
        def build(name):
            binary=Path(tmp)/name
            subprocess.run(['c++','-O3','-std=c++17',HERE/(name+'.cpp'),'-o',binary],check=True)
            return binary
        f=StringIO()
        write_actions(f)
        rows=subprocess.check_output([build('pair_minimum'),'--edge-census'],input=f.getvalue(),text=True)
        result=subprocess.check_output([build('twist_middle')],input=tables()+rows,text=True)
    print(result)
    validate(result)
    n,t=map(int,result.splitlines()[-1].split())
    require(n==ways(-1,11),'normal count')
    paths=[(0,b)+w for b in seconds('-') for w in words(2)]
    ids=checked('-',4)
    n11,n12=[sum(ways(paths[i][-1],d-4) for i in ids) for d in (11,12)]
    # Every normalized length-11 orbit has size <=48 and one checked
    # prefix. Ties are invariant. Apply a lower bound to UNtied faces.
    high=14*n11-(7*n-t)//48
    print('parents',n11,'prior children',n12,'upper bound',high,'saving >=',1-high/n12)


if __name__=='__main__': main()
