"""Replay the frozen mixed sample without rebuilding any shells.

Run python3 -B lower/h200/six_mixed_witnesses.py from the repository root.
Only the fixed catalogue and archived bytes determine the replay. No
live completion ledger or priority calculation participates.
"""
from pathlib import Path
from inverse_six_test import conjugate
from model import frames,group_actions,identity,play,require,rotations,solved,step,undo
from order_six import audit,fmt,targets
from twist_ball import key
from run import parse

BANK=Path(__file__).resolve().parent/'results/six-mixed/10610'
GROUP=(*range(10610,10616),*range(10658,10664),*range(11344,11350))
HITS={10614,10661,10663,11344,11345}
CONTROL=6287
HINT='32708d85037378a0'


def samples(q):
    """Audit the five additions only. The planted control is never counted."""
    found=audit(q,(BANK/'words.tsv').read_text().splitlines())
    require(set(found)==HITS and all(len(w)==23 for w in found.values()),'mixed word set')
    return found


def unpack(token,k):
    require(0<=token<12<<(4*k),'frame or path out of bounds')
    return rotations[token>>(4*k)],[(token>>(4*j))&15 for j in reversed(range(k))]


def rename_back(p,w):
    m=conjugate(bytes(p.index(j) for j in identity))
    return [m[x] for x in w]


def verify(q):
    words=samples(q)
    control=audit(q,(BANK/'control.tsv').read_text().splitlines())
    require(set(control)=={CONTROL} and len(control[CONTROL])==17,'mixed control')
    expected=words|control
    # The control uses the seventh sorted ordinary image of this exact
    # case. The 18 real targets use their original queue coordinates.
    variants=sorted({x for a,b in group_actions()
                     if (x:=step(b,step(q[CONTROL],a)))[24]==24})
    require(len(variants)==8,'control orbit')
    lifted=variants[6]
    p,_=next((p,c) for p,c in group_actions() if step(c,step(q[CONTROL],p))==lifted)
    seed=key(play(solved,parse(HINT)[:8]))[24:36]
    records=[]
    for line in (BANK/'matches').read_text().splitlines():
        i,k,l,g,left,right=map(int,line.split())
        require(i in expected and 0<=g<len(group_actions()),'unexpected match label')
        require((k,l)==((8,9) if i==CONTROL else (11,12)),'split')
        require(i==CONTROL or i in GROUP,'outside mixed sample')
        r,w=unpack(left,k)
        s,z=unpack(right,l)
        if i==CONTROL:
            t=lifted
            require(play(step(solved,r),w)[24:36]==seed,'wrong control edge')
        else:
            t=q[i]
        a,b=group_actions()[g]
        mid=play(step(t,r),w)
        require(step(b,step(mid,a))==play(step(solved,s),z),'raw midpoint mismatch')
        u=rename_back(r,w+rename_back(a,undo(z)))
        require(play(t,u) in frames,'frame undo')
        if i==CONTROL:u=rename_back(p,u)
        records.append(f'{i}\t{q[i].hex()}\t{fmt(u)}')
    require(audit(q,records)==expected,'independent reconstruction mismatch')
    return words


if __name__=='__main__':
    result=verify(targets())
    print('verified mixed control and additions',sorted(result))
