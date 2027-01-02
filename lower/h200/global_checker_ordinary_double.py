"""Exact labelled B-coset audit against every A, AA, ABA middle."""
from global_checker_all_stripes import *
from family_wave_mixed_incidence_verify import components
from itertools import product
from pathlib import Path

def compatible():
    start=perf_counter()
    p=play(identity,(0,3,9))
    co,tr=components(B)
    active=bytes(range(24))+bytes(i for i in range(36,60) if i not in sites)
    passive=bytes(range(24,36))+bytes(sites)
    # inv(w) h p in B iff h p = w b. Test the two independent supports.
    def lookup(group,zone):
        images={mul(h,zone) for h in group}
        pairs=[(h,mul(h,p)) for h in group]
        def test(w):
            b=inv(w)
            return [h for h,x in pairs if mul(mul(b,x),zone) in images]
        return test
    left,right=lookup(co,active),lookup(tr,passive)
    fs=(*A,*(i+8 for i in A))
    bs=(*B,*(i+8 for i in B))
    candidates=[()]+[(i,) for i in fs]+list(product(fs,fs))+list(product(fs,bs,fs))
    hits=[]
    for w in candidates:
        m=play(identity,w)
        t=right(m)
        if not t:continue
        h=left(m)
        if not h:continue
        hits.append((w,[mul(x,y) for x in h for y in t]))
    print('compatible',[(w,len(z)) for w,z in hits])
    require(all(len(w)==3 for w,z in hits),'no shorter middle')
    return hits

def run():
    start=perf_counter()
    hits=compatible()
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
    data={v%(1<<48):v>>160 for v in shell()}
    rank={edge(play(identity,trits(i))):i for i in range(81)}
    def price(q):
        r=mul(mul(flip,q),flip)
        j=rank[edge(r)]
        return next(d for d in range(12) if d==11 or data[code(r)]>>(81*d+j)&1)
    done=set()
    for line in Path(sys.argv[1]).read_text().splitlines():
        n,w,shift=line.split()
        if n in done:continue
        done.add(n)
        base=play(identity,[int(t,16) for t in w[:-3]])
        costs=Counter(int(n)+len(mid)+price(mul(base,inv(h))) for mid,ls in hits for h in ls)
        print(n,costs)
    print(perf_counter()-start)
if __name__=='__main__':run()
