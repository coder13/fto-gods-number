"""Native inverse lookup for all three-turn patches. Input is a legal state."""
from global_checker_near_rectangle import generate
from global_checker_trim_rectangle import Trimmed,EXCLUDED,exception
from global_checker_rectangle_membership import (A,B,sites,signature,solved,play,step,
    undo,inv,trits,btrits,identity,rotations,tags,pairs,require)
from random import Random
from time import perf_counter

def marks(s):
    return [(s[v],s[sites[0x840b132a6579>>(4*i)&15]]) for i,v in enumerate(sites)]

def b_exception(k):
    w=[] if k in {44,50,52,68,70,76} else [0,1,0,1,3,5,2,4,3]
    return play(identity,[B[m%4]+8*(m//4) for m in w])[:24]

class Expanded:
    def __init__(self):
        self.prior=Trimmed()
        self.rows={}
        self.lut={}
        self.by_mark={tuple(p[i] for i in sites):p for p in self.prior.a}
        require(len(self.by_mark)==11520,'faithful A')
        for *w,a in generate():
            w=tuple(w)
            s=play(solved,w)
            if w not in self.lut:
                self.lut[w]=dict(zip(marks(s),sites))
                require(len(self.lut[w])==12,'injective opening')
            u=play(s,trits(a))
            key=signature(u)
            require(key not in self.rows and key not in self.prior.rows,'duplicate key')
            self.rows[key]=(w,a,u)

    def match(self,s):
        row=self.rows.get(signature(s))
        if row is None:return self.prior.match(s)
        w,a,u=row
        tail=self.prior.tails.get(bytes(u.index(v) for v in s[24:36]))
        if tail is None:return None
        k,r,back=tail
        y=step(s,back)
        z=play(y,undo(trits(a)))
        g=self.by_mark.get(tuple(self.lut[w].get(m) for m in marks(z)))
        if g is None or play(g,trits(a))[:24]==exception(a):return None
        v=play(step(play(solved,w),g),trits(a))
        lut=dict(zip(tags(v),pairs))
        p=bytearray(24)
        for (h,l),m in zip(pairs,tags(y)):
            if m not in lut:return None
            p[h],p[l]=lut[m]
        b=self.prior.by_tag.get(bytes(p))
        if b is None or step(v,b)!=y:return None
        if k in EXCLUDED and play(b,btrits(k))[:24]==b_exception(k):return None
        return w,a,g,b,k,r

def audit():
    start=perf_counter()
    m=Expanded()
    setup=perf_counter()-start
    rng=Random(4629)
    lookup={x[:24]:x for x in m.prior.a}
    ks=sorted(EXCLUDED)
    start=perf_counter()
    for i,(w,a,u) in enumerate(m.rows.values()):
        k=ks[i%32]
        r=i%12
        g0=lookup[step(exception(a),inv(play(identity,trits(a)))[:24])]
        b0=m.prior.by_tag[step(b_exception(k),inv(play(identity,btrits(k)))[:24])]
        g,b=rng.choice(m.prior.a),rng.choice(m.prior.b)
        while g==g0:g=rng.choice(m.prior.a)
        while b==b0:b=rng.choice(m.prior.b)
        for x,y in ((g,b),(g0,b),(g,b0)):
            v=play(step(play(solved,w),x),trits(a))
            s=step(play(step(v,y),btrits(k)),rotations[r])
            expected=(w,a,g,b,k,r) if (x,y)==(g,b) else None
            require(m.match(s)==expected,'patch membership')
    print(len(m.rows),'rows, 3 tests each, setup',setup,'scan incl generation',perf_counter()-start)

if __name__=='__main__':audit()
