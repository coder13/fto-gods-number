"""Count union by final-side zero-edge blocks on one fixed edge."""
from collections import Counter
from time import perf_counter
from global_checker_two_run_index import panel,short,sides,target,edge,play,frames,require,undo,check
from global_checker_two_run_sample import groups,sample,compose,inv,moves
from global_checker_rectangle_membership import bank,solved,identity
import sys

def mul(x,p):
    return p.translate(x+bytes(256-len(x)))

class Blocks:
    def __init__(self,s,banks):
        self.s=s
        self.left=banks[s]
        self.zero={mul(solved,g)[:24]:inv(g) for g in bank(sides[1-s])}
        require(len(self.zero)==11520,'free corners')
        self.tail={}
        for e,qs in banks[1-s].items():
            q0=qs[0][0]
            back=inv(q0)
            prices=[[],[]]
            for q,v in qs:
                h=mul(back,q)
                require(self.zero[mul(solved,h)[:24]]==inv(h),'relative action')
                prices[1].append((h[:24],v))
                if len(v)<=5:prices[0].append((h[:24],v))
            self.tail[e]=q0,prices
        self.rows={}
        self.stats=Counter()
        self.total=0
        self.tests=0

    def normalize(self,y):
        return mul(y,self.zero[y[:24]])

    def corners(self,d):
        c,e,k,_=d
        self.tests+=len(self.tail[e][1][k])
        return {mul(c,h) for h,v in self.tail[e][1][k]}

    def insert(self,r,w):
        s=self.s
        require(r['side']==s and len(w)==12,'budget')
        x=play(frames[r['frame']],w)
        e=groups[1-s][r['b']]
        q0,prices=self.tail[e]
        before=self.total
        for p,u in self.left[groups[s][r['a']]]:
            y=mul(mul(x,p),q0)
            require(edge(y)==target,'edge')
            z=self.normalize(y)
            k=int(len(u)<=5)
            d=(y[:24],e,k,w+u)
            self.stats['entries']+=1
            self.stats['raw']+=len(prices[k])
            old=self.rows.get(z)
            if old is None:
                self.rows[z]=d
                self.total+=len(prices[k])
            elif isinstance(old,tuple) and old[:2]==d[:2]:
                self.stats['same']+=1
                if k>old[2]:
                    self.total+=len(prices[k])-len(prices[old[2]])
                    self.rows[z]=d
            else:
                if isinstance(old,tuple):
                    old=[self.corners(old),[old]]
                    self.rows[z]=old
                    self.stats['expanded']+=1
                prev=len(old[0])
                old[0].update(self.corners(d))
                old[1].append(d)
                self.total+=len(old[0])-prev
        return self.total-before

    def lookup(self,y):
        if edge(y)!=target:return None
        old=self.rows.get(self.normalize(y))
        if old is None:return None
        for c,e,k,w in ([old] if isinstance(old,tuple) else old[1]):
            for h,v in self.tail[e][1][k]:
                if mul(c,h)==y[:24]:
                    return undo(w+v)
        return None

def controls(banks):
    _,stem,f,a,b=next(sample(0,11))
    ix=Blocks(0,banks)
    gains=[]
    for m in sides[0][:3]:
        w=stem+(m,)
        i=groups[0].index(compose(inv(edge(moves[m])),groups[0][a]))
        gains.append(ix.insert(dict(side=0,frame=f,a=i,b=b),w))
    require(gains==[201080,165094,155322],'triple')
    print('control',gains,ix.stats,ix.tests)

def main(n):
    start=perf_counter()
    banks=list(map(short,sides))
    ix=[Blocks(s,banks) for s in range(2)]
    ready=perf_counter()
    data=list(panel(n))
    require(len(data)==2*n,'panel')
    generated=perf_counter()
    for r,w in data:ix[r['side']].insert(r,w)
    end=perf_counter()
    for side in ix:print(side.s,side.stats,len(side.rows),side.tests,side.total)
    # Explicitly replay two tail boundaries on every arrival.
    for r,w in data:
        s=r['side']
        x=play(frames[r['frame']],w)
        L=banks[s][groups[s][r['a']]]
        R=banks[1-s][groups[1-s][r['b']]]
        for p,u in [L[0],L[-1]]:
            y=mul(mul(x,p),R[-1 if len(u)<=5 else 0][0])
            ans=ix[s].lookup(y)
            require(ans is not None,'lookup')
            check(y,ans)
    gross=sum(o.total for o in ix)
    if n in (32,128):require(gross=={32:13468542,128:53889495}[n],'reference')
    print('sum before cross-side overlap',gross,'setup/sample/count/replay',
          ready-start,generated-ready,end-generated,perf_counter()-end)
    controls(banks)
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 32)
