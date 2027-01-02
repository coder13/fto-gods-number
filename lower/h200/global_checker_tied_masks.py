"""Local fixed-trit multiple arrivals with cost-aware transport of shell misses."""
from global_checker_all_membership import read
from global_checker_all_stripes import *
from functools import lru_cache
from collections import defaultdict

def run(n,ordinary=False):
    start=perf_counter()
    selected=sorted(read(),key=lambda r:r[-1]/r[-2])[:n]
    if ordinary:
        from random import Random
        selected=Random(1141692).sample([r for r in read() if r[-3]==24],n)
    ag=bank(A)
    bg=bank(B)
    undo={p[:24]:inv(p) for p in bg}
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    # B is the conjugate by the physical swap p, including corner coordinates.
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')[:24]
    def conjugate(c):return mul(mul(flip,c),flip)
    data={v%(1<<48):v>>160 for v in shell()}
    mask={p[:24]:data[code(conjugate(p[:24]))] for p in bg}
    misses=[(c,i) for c,r in mask.items() for i in range(81) if not (r>>(810+i)&1)]
    require(len(misses)==32,'shell')
    @lru_cache(None)
    def cover(rel,d):
        return sum(((mask[mul(rel,c)]>>(81*(23-d)+i))&1)<<j for j,(c,i) in enumerate(misses))
    from global_checker_stabilizer_panel import stabilizer,S,PAIRS
    K=stabilizer(bg,S,PAIRS)
    perm={p[:24]:p for p in bg}
    from global_checker_rectangle_membership import btrits
    tails=[play(identity,btrits(i)) for i in range(81)]
    checked=set()
    setup=perf_counter()
    stats=Counter()
    keys=Counter()
    for sig0,w,a,nrep,raw,old in selected:
        t=play(identity,trits(a))
        lab=play(identity,w+trits(a))
        buckets=defaultdict(list)
        for p in ag:
            r=data[code(mul(t,p))]
            d=len(w)+next(j for j in range(12) if j==11 or (r>>(81*j+a))&1)
            if d>16:continue
            y=mul(lab,p)
            z=mul(y,undo[y[:24]])
            buckets[mul(solved,z)].append((d,y[:24]))
        k=K(mul(solved,lab))
        counts=Counter()
        for norm,bucket in buckets.items():
            bucket.sort()
            cost,c=bucket[0]
            if cost<=12:counts['baseline']+=1;continue
            if cost!=13:counts['deferred']+=1;continue
            counts['anchor']+=1
            bits=0
            for d,b in bucket[1:]:
                rel=mul(inv(b),c)
                require(rel in k and rel!=identity[:24],'stabilizer')
                if (rel,d) not in checked:
                    # Restore each concrete entry from its common normalized state.
                    x0=norm
                    anchor=mul(x0,perm[c])
                    other=mul(x0,perm[b])
                    for j,(u,i) in enumerate(misses):
                        h=mul(perm[mul(u,inv(tails[i][:24]))],tails[i])
                        v=mul(perm[rel],h)
                        require(mul(anchor,h)==mul(other,v),'physical transport')
                        costbit=(data[code(conjugate(v[:24]))]>>(81*(23-d)+i))&1
                        require(costbit==((cover(rel,d)>>j)&1),'budget')
                    checked.add((rel,d))
                keys[rel,d]+=1
                bits|=cover(rel,d)
                if bits.bit_count()==32:
                    counts['complete']+=1
                    counts['via'+str(d)]+=1
                    break
            counts['holes']+=32-bits.bit_count()
        require(counts['baseline']==old,'baseline')
        stats.update(counts)
    print('unweighted representative rows',len(selected),stats)
    print('tests',sum(keys.values()),'patterns',len(keys),'top',sorted(keys.values(),reverse=True)[:8])
    print('setup',setup-start,'trial',perf_counter()-setup)
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 8,len(sys.argv)>2)
