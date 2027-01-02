"""Exact native membership in the selected 705 B-start/A/B rectangles."""
from global_checker_rectangle_data import A,B,rings,signature,inputs,seed,trits
from model import identity,play,step,rotations,solved,undo,require
from random import Random
from time import perf_counter

def inv(p):
    return bytes(p.index(i) for i in range(len(p)))

def bank(faces):
    generators=[play(identity,[a,b,a+8,b+8]) for a in faces for b in faces if a!=b]
    q=[identity]
    seen={identity}
    for p in q:
        for g in generators:
            t=g.translate(p+bytes(196))
            if t not in seen:
                seen.add(t)
                q.append(t)
    require(len(q)==11520 and all(x[24:36]==identity[24:36] for x in q),'kernel')
    return q

sites=(45,46,47,48,49,50,54,55,56,57,58,59)
pairs=((0,1),(2,3),(4,5),(6,7),(9,10),(11,8),(13,14),(15,12),(16,17),(18,19),(20,21),(22,23))
def tags(s):return [(s[i],s[j]) for i,j in pairs]
def palette(s):return bytes(s[i] for i in sites)
def btrits(k):return [m+8*(d-1) for j,m in enumerate(B) if (d:=k//3**j%3)]

class Matcher:
    def __init__(self,rows=None,opening=seed):
        self.opening=opening
        self.rows={}
        for i,j in (inputs() if rows is None else rows):
            x=play(solved,self.opening(i)+trits(j))
            self.rows[signature(x)]=(i,j,x)
        self.a=bank(A)
        self.b=bank(B)
        self.by_color={palette(step(solved,p)):p for p in self.a}
        self.by_tag={p[:24]:p for p in self.b}
        require(len(self.by_color)==len(self.by_tag)==11520,'faithful keys')
        require(all(palette(play(solved,self.opening(i)))==palette(solved) for i,j,x in self.rows.values()),'palette drift')
        self.tails={}
        for k in range(81):
            t=play(identity,btrits(k))
            for r,rot in enumerate(rotations):
                g=step(t,rot)
                self.tails[g[24:36]]=(k,r,inv(g))
        require(len(self.tails)==972,'edge lifts')

    def match(self,s):
        row=self.rows.get(signature(s))
        if row is None:return None
        i,j,x=row
        pull=bytes(x.index(v) for v in s[24:36])
        tail=self.tails.get(pull)
        if tail is None:return None
        k,r,back=tail
        y=step(s,back)
        a=self.by_color.get(palette(play(y,undo(trits(j)))))
        if a is None:return None
        u=play(step(play(solved,self.opening(i)),a),trits(j))
        # B fixes this palette on zero-edge actions. Infer its corner
        # pullback from ordered pairs and verify every site at the end.
        lut=dict(zip(tags(u),pairs))
        p=bytearray(24)
        for (h,l),key in zip(pairs,tags(y)):
            if key not in lut:return None
            p[h],p[l]=lut[key]
        b=self.by_tag.get(bytes(p))
        if b is None or step(u,b)!=y:return None
        return i,j,a,b,k,r

def test(rows=None,opening=seed):
    start=perf_counter()
    m=Matcher(rows,opening)
    if rows is not None:require(len(m.rows)==len(rows),"distinct signatures")
    setup=perf_counter()-start
    rnd=Random(705)
    controls=[]
    for i,j,x in m.rows.values():
        a,b=rnd.choice(m.a),rnd.choice(m.b)
        k,r=rnd.randrange(81),rnd.randrange(12)
        y=step(play(step(play(step(play(solved,m.opening(i)),a),trits(j)),b),btrits(k)),rotations[r])
        controls.append((y,(i,j,a,b,k,r)))
    start=perf_counter()
    for y,expected in controls:
        require(m.match(y)==expected,'positive')
    elapsed=perf_counter()-start
    neg=0
    for y,_ in controls:
        z=bytearray(y)
        # Preserve edges, corners, and the palette used to decode A.
        # The other palette must match the reconstructed full action.
        w=next(j for j in (37,38,39,40,41,42,43,44,51,52,53) if z[j]!=z[36])
        z[w],z[36]=z[36],z[w]
        require(m.match(bytes(z)) is None,'negative')
        neg+=1
    print('positive',len(controls),'negative',neg,'setup',round(setup,4),'positive scan',round(elapsed,4))
if __name__=='__main__': test()
