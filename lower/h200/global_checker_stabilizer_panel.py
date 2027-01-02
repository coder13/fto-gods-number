"""New signatures from three-turn openings rejected by the injectivity guard."""
from global_checker_stabilizer_rows import A,B,S,sites,bank,identity,mul,inv,require,Counter,canonical,distribution
from global_checker_near_rectangle import product,generate,inputs,opening,signature,play,solved,trits
from global_checker_trim_rectangle import exception
from global_checker_pair_separation import PAIRS
from global_checker_near_membership import marks
from functools import lru_cache
from time import perf_counter

def stabilizer(group,zone,pairs):
    perms={bytes(zone.index(g[i]) for i in zone):g[:24] for g in group}
    require(len(perms)==11520,'faithfulness')
    pairs=[(zone.index(i),zone.index(j)) for i,j in pairs]
    oriented=[z for i,j in pairs for z in [(i,j),(j,i)]]
    require(all(all((p[i],p[j]) in oriented for i,j in pairs) for p in perms),'pairs')
    @lru_cache(None)
    def find(x):
        opts=[[(a,b) for a,b in oriented if x[a]==x[i] and x[b]==x[j]] for i,j in pairs]
        result=set()
        for images in product(*opts):
            if len({min(a,b) for a,b in images})!=6:continue
            p=bytearray(12)
            for (i,j),(a,b) in zip(pairs,images):p[i],p[j]=a,b
            c=perms.get(bytes(p))
            if c is not None:result.add(c)
        require(identity[:24] in result,'identity')
        return frozenset(result)
    return lambda s:find(bytes(s[i] for i in zone))

def extra():
    old={signature(play(solved,opening(p)+trits(a))) for p,a in inputs()}
    old.update(signature(play(solved,w+trits(a))) for *w,a in generate())
    require(len(old)==7008,'prior')
    rows={}
    for faces in [(A,B,B),(A,A,B),(B,A,B)]:
        for w in product(*[list(f)+[m+8 for m in f] for f in faces]):
            s=play(solved,w)
            if len(set(marks(s)))==12:continue
            for a in range(81):
                x=play(s,trits(a))
                sig=signature(x)
                if sig not in old:rows.setdefault(sig,(*w,a))
    return rows

def main():
    start=perf_counter()
    a,b=bank(A),bank(B)
    pairB=[(v,sites[j]) for i,v in enumerate(sites) if i<(j:=0x840b132a6579>>(4*i)&15)]
    left=stabilizer(a,sites,pairB)
    right=stabilizer(b,S,PAIRS)
    lookup={v[:24]:v for v in b}
    group=[(g,inv(g)) for g in lookup]
    require(set(lookup)=={v[:24] for v in a},'corner group')
    canon=canonical()
    memo={}
    hist=Counter()
    samples={}
    rows=extra()
    for sig,(*w,t) in rows.items():
        x=play(identity,w+trits(t))
        y=mul(solved,x)
        h,k=left(y),right(y)
        pair=frozenset((canon(h),canon(k)))
        if pair not in memo:memo[pair]=sum(distribution(h,k,group).values())
        # The excluded total A action is trits(t) followed by g.
        g=mul(inv(play(identity,trits(t))[:24]),exception(t))
        back=inv(g)
        singleton=sum(mul(mul(back,c),g) in k for c in h)==1
        blocks=memo[pair]-singleton
        hist[blocks]+=1
        samples.setdefault((pair,singleton),(x,g,blocks))
    count=sum(n*m for n,m in hist.items())
    print('rows',len(rows),'distribution',sorted(hist.items()),'blocks',count,'mass',count*933088,'seconds',perf_counter()-start,flush=True)
    # Full physical control: normalize the labelled corners with a B
    # edge-fixing action and compare all 60 visible sites.
    for x,g,blocks in samples.values():
        found=set()
        for p in a:
            if p[:24]==g:continue
            z=mul(x,p)
            n=mul(z,lookup[inv(z[:24])])
            require(n[:24]==identity[:24] and n[24:36]==x[24:36],'normalization')
            found.add(mul(solved,n))
        require(len(found)==blocks,'physical count')
    print('full controls',len(samples),'seconds including audit',perf_counter()-start)
if __name__=='__main__':main()
