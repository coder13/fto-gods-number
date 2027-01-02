"""Inverted two-palette postings for exact incremental paired-tail unions."""
from global_checker_two_run_separate import split, zones, proj, residual
from global_checker_two_run_sample import (short,sides,sample,target,check,
    undo,require,frames,play,edge)
from itertools import islice
from collections import defaultdict,Counter
from time import perf_counter
import sys

def price(bucket):
    return min(len(w) for _,w in bucket)

def states(row,body):
    index,_,s,x=row
    for p,u in index[1-s][body[1-s]]:
        first=p.translate(x+bytes(196))+bytes(196)
        for q,v in index[s][body[s]]:
            if len(u)+len(v)<=11:
                yield q.translate(first),u+v

class Index:
    def __init__(self):
        self.posts=[defaultdict(dict),defaultdict(dict)]
        self.rows=[]
        self.keys={}
        self.count=0
        self.stats=Counter()

    def insert(self,row,opening):
        index,total,s,x=row
        # For a fixed x and side, the target edge forces both trits.
        if (x,s) in self.keys:
            self.stats['identical']+=1
            return 0
        tied=[{c for c,b in a.items() if len(b)>1} for a in index]
        raw=list(residual(row,tied)) if all(tied) else []
        self.stats['internal_tests']+=len(raw)
        loss=len(raw)-len(set(raw))
        self.stats['internal_loss']+=loss
        # Build only the two lists of actual colour coincidences.
        matches=[defaultdict(list),defaultdict(list)]
        for side in range(2):
            for color,bucket in index[side].items():
                new=price(bucket)
                for prior,old in self.posts[side].get(color,{}).items():
                    matches[side][prior].append((color,new,old))
        # A body shared by k previous rows gets a single new mask.
        bodies=defaultdict(list)
        for j in matches[0].keys() & matches[1].keys():
            self.stats['both']+=1
            for a,n,o in matches[0][j]:
                for b,m,p in matches[1][j]:
                    if n+m<=11 and o+p<=11:
                        bodies[a,b].append(j)
        self.stats['shared_bodies']+=len(bodies)
        overlap=0
        for body,priors in bodies.items():
            now={y for y,_ in states(row,body)}
            old={y for j in priors for y,_ in states(self.rows[j][0],body)}
            self.stats['cross_tests']+=len(now)+len(old)
            overlap+=len(now&old)
        self.stats['cross_loss']+=overlap
        delta=total-loss-overlap
        require(delta>=0,'negative contribution')
        for side in range(2):
            for color,bucket in index[side].items():
                self.posts[side][color][len(self.rows)]=price(bucket)
        self.keys[x,s]=len(self.rows)
        self.rows.append((row,opening))
        self.count+=delta
        return delta

    def lookup(self,body):
        """All visible corner hits and one solving sequence per hit."""
        a,b=(p.get(c,{}) for p,c in zip(self.posts,body))
        result={}
        for j in a.keys() & b.keys():
            if a[j]+b[j]>11:continue
            row,w=self.rows[j]
            for y,uv in states(row,body):
                require(edge(y)==target and tuple(proj(y,z) for z in zones)==body,'owner')
                result.setdefault(y[:24],(y,undo(w+uv)))
        return result

def panel(n):
    for s in range(2):
        for _,w,f,a,b in islice(sample(s),n):
            yield dict(side=s,opening=''.join(format(m,'x') for m in w),frame=f,a=a,b=b),w

def run(n):
    start=perf_counter()
    banks=list(map(short,sides))
    ready=perf_counter()
    inputs=list(panel(n))
    require(len(inputs)==2*n,'panel exhausted')
    sampled=perf_counter()
    data=[(split(r,banks),w) for r,w in inputs]
    built=perf_counter()
    for order in (data,data[::-1]):
        ix=Index()
        then=perf_counter()
        for row,w in order:ix.insert(row,w)
        elapsed=perf_counter()-then
        require(all(ix.insert(r,w)==0 for r,w in data),'repeat')
        print(ix.count,dict(ix.stats),round(elapsed,4))
        if order is data:ref=ix
        else:require(ref.count==ix.count,'reverse')
    for row,w in data:
        idx,_,s,x=row
        body=tuple(min(a,key=lambda k:price(a[k])) for a in idx)
        hits=ix.lookup(body)
        require(hits and hits.keys()==ref.lookup(body).keys(),'body')
        for y,u in hits.values():check(y,u)
    print('banks, sample, split, all',ready-start,sampled-ready,built-sampled,perf_counter()-start)
    if n==32:require(ix.count==13468542,'reference')
    return data
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 32)
