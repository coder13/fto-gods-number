"""Exact membership for the single chosen transporter per directed stripe."""
from global_checker_all_stripes import (banks,edge,inv,sig,table,mul,solved,
    identity,play,require,trits,apply,reps,ROOT)
from global_checker_rectangle_membership import btrits,rotations
from time import perf_counter
from random import Random

def read():
    for line in (ROOT/'lower/h200/results/global-all-stripes.tsv').read_text().splitlines():
        k,t,a,n,m,z=line.split()
        yield bytes.fromhex(k),[int(c,16) for c in t if c!='-'],int(a),int(n),int(m),int(z)

class Matcher:
    def __init__(self):
        self.side,_=reps()
        self.back=[(inv(p),table(inv(c[:60]))) for p,c in self.side]
        self.owner={}
        self.data=list(read())
        for i,(k,w,a,n,_,_) in enumerate(self.data):
            x=play(solved,w+trits(a))
            require(sig(x)==k,'key')
            seen=set()
            for j,op in enumerate(self.side):
                t=sig(apply(x,op))
                if t in seen:continue
                seen.add(t)
                require(t not in self.owner,'owners')
                self.owner[t]=i,j
            require(len(seen)==n,'size')
        require(len(self.owner)==246400,'all')
        self.tails={edge(mul(play(identity,btrits(i)),r)):inv(mul(play(identity,btrits(i)),r))
            for i in range(81) for r in rotations}
        require(len(self.tails)==972,'tails')
        self.build,undo=banks()
        self.undo={mul(solved[:24],p):q for p,q in undo.items()}
        self.last=None

    def normalize(self,x):
        return mul(x,self.undo[x[:24]])

    def load(self,i):
        if self.last==i:return
        _,w,a,_,m,z=self.data[i]
        self.x=play(solved,w+trits(a))
        self.allowed=self.build(a,min(11,12-len(w)))
        self.keys={self.normalize(mul(self.x,p)) for p in self.allowed}
        require((len(self.allowed),len(self.keys))==(m,z),'count audit')
        self.last=i

    def hit(self,x):
        i,j=self.owner[sig(x)]
        self.load(i)
        y=apply(x,self.back[j])
        e=mul(inv(edge(self.x)),edge(y))
        return self.normalize(mul(y,self.tails[e])) in self.keys

def main():
    begin=perf_counter()
    m=Matcher()
    rng=Random(1141692)
    start=perf_counter()
    controls=0
    for length in range(7):
        rows=[i for i,v in enumerate(m.data) if len(v[1])==length]
        for i in rng.sample(rows,min(len(rows),3)):
            m.load(i)
            for _ in range(8):
                y=mul(m.x,rng.choice(m.allowed))
                y=play(y,btrits(rng.randrange(81)))
                y=mul(y,rng.choice(rotations))
                k=sig(apply(y,rng.choice(m.side)))
                t,j=m.owner[k]
                require(i==t,'group')
                x=apply(y,m.side[j])
                require(m.hit(x),'planted')
                # Change only centres by an even permutation until the
                # normalized key falls outside the exact selected bank.
                for trial in range(30):
                    z=bytearray(m.x)
                    a,b,c=rng.sample([45,46,47,48,49,50,54,55,56,57,58,59],3)
                    z[a],z[b],z[c]=z[b],z[c],z[a]
                    if m.normalize(bytes(z)) not in m.keys:break
                else:raise ValueError('miss construction')
                require(not m.hit(apply(bytes(z),m.side[j])),'negative')
                controls+=1
    print('controls per outcome',controls,'setup',start-begin,'checks',perf_counter()-start)
if __name__=='__main__':main()
