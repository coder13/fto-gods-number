"""Count distinct B blocks in one full A-offset row even for repeated marks."""
from collections import Counter
from itertools import combinations
from time import perf_counter
from global_checker_conjugate_rows import A,B,bank,sites,S,table,mul,inv,identity,require,moves

def balanced():
    # Positions of three copies of each of four labels.
    def fill(x,c):
        if c==3:
            yield x
            return
        for tri in combinations([i for i,v in enumerate(x) if v==3],3):
            y=bytearray(x)
            for i in tri:y[i]=c
            yield from fill(bytes(y),c+1)
    yield from fill(bytes([3]*12),0)

def catalog(faces,zone):
    actions=[(bytes(zone.index(p[i]) for i in zone),p[:24]) for p in bank(faces)]
    seen=set()
    records=[]
    for x in balanced():
        if x in seen:continue
        tr=x+bytes(244)
        stab=[]
        before=len(seen)
        for p,c in actions:
            y=p.translate(tr)
            seen.add(y)
            if y==x:stab.append(c)
        n=len(seen)-before
        require(n*len(stab)==11520,'orbit')
        records.append((x,n,frozenset(stab)))
    require(len(seen)==369600,'balanced')
    return records

def canonical():
    gens=[(moves[i][:24],inv(moves[i][:24])) for i in B]
    cache={}
    def canon(h):
        if h not in cache:
            cache[h]=h
            q=[h]
            for k in q:
                for g,b in gens:
                    z=frozenset(mul(mul(b,c),g) for c in k)
                    if z not in cache:
                        cache[z]=h
                        q.append(z)
        return cache[h]
    return canon

def distribution(h,k,group):
    if len(h)>len(k):h,k=k,h
    if len(h)==1:return {1:11520}
    hist=Counter()
    for g,back in group:
        hist[sum(mul(mul(back,c),g) in k for c in h)]+=1
    require(all(n%r==0 for r,n in hist.items()),'whole cells')
    return {r:n//r for r,n in hist.items()}

def main():
    start=perf_counter()
    canon=canonical()
    a=catalog(A,sites)
    b=catalog(B,S)
    ca,cb=[Counter() for _ in range(2)]
    for records,c in [(a,ca),(b,cb)]:
        for x,n,h in records:c[canon(h)]+=n
    print('types',len(ca),len(cb),len(a),len(b),'mass by stabilizer',sorted((len(h),n) for h,n in ca.items()),flush=True)
    _,classes=table()
    group=[(g,inv(g)) for g in classes]
    result=Counter()
    memo={}
    for h,n in ca.items():
        for k,m in cb.items():
            pair=frozenset((h,k))
            if pair not in memo:
                memo[pair]=distribution(h,k,group)
            d=memo[pair]
            require((sum(d.values())==11520)==({classes[t] for t in h}&{classes[t] for t in k}=={identity[:24]}),'class criterion')
            result[sum(d.values())]+=n*m
    require(sum(result.values())==369600**2,'pair tally')
    print(len(memo),sorted(result.items()),sum(i*n for i,n in result.items()),'seconds',perf_counter()-start)

if __name__=='__main__':main()
