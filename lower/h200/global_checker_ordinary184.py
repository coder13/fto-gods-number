"""Literal directed-edge routes to ordinary Y. Costs exclude unpaid final B."""
from global_checker_all_stripes import *
from global_checker_rectangle_membership import btrits,rotations,palette
from global_checker_stabilizer_rows import balanced
from global_checker_cells import HIST
from hashlib import sha256
from pathlib import Path
from collections import defaultdict

def literal():
    q={}
    queue=[]
    def add(k,w,a):
        if k not in q:
            q[k]=w,a
            queue.append(k)
    for a in range(81):add(sig(play(solved,trits(a))),(),a)
    ops=list(map(conjugator,map(edge,moves)))
    for k in queue:
        w,a=q[k]
        for i,f in enumerate(ops):add(f(k),(i,)+w,a)
    require(len(q)==246400,'directions')
    return q

def index():
    ops=[(bytes(sites.index(g[i]) for i in sites),g) for g in bank(A)]
    lookup={}
    colors=bytes(sorted(set(palette(solved))))
    for seed in balanced():
        x=seed.translate(table(colors))
        if x in lookup:continue
        h=[]
        for p,g in ops:
            y=mul(x,p)
            lookup[y]=h,g
            if y==x:h.append(g)
    require(len(lookup)==369600,'balanced')
    return lookup

def main(path):
    start=perf_counter()
    raw=Path(path).read_bytes()
    require(sha256(raw).hexdigest()=='e321ba64ef263f62a5743c8af7c201c60ee3d65b167b59b1a37d39e48442a7da','frozen')
    ys=[bytes.fromhex(line.split()[2]) for line in raw.decode().splitlines()]
    q=literal()
    lookup=index()
    tails={edge(mul(play(identity,btrits(i)),r)):(play(identity,btrits(i)),r)
           for i in range(81) for r in rotations}
    undo={mul(solved,p)[:24]:inv(p) for p in bank(B)}
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    data={x%(1<<48):x>>160 for x in shell()}
    prefixes=[()]
    for i in range(3):
        prefixes.extend([p+(m,) for p in prefixes if len(p)==i for m in range(16) if not p or p[-1]%8!=m%8])
    choices=[(p,conjugator(inv(edge(play(identity,p))))) for p in prefixes]
    setup=perf_counter()
    counts=Counter()
    groups=defaultdict(dict)
    provenance={}
    sources=defaultdict(set)
    for j,y in enumerate(ys):
        v=bytearray(solved)
        v[24:36]=y[:12]
        for i,z in zip(sites,y[12:]):v[i]=z
        key=sig(v)
        seen=set()
        for pre,f in choices:
            w,a=q[f(key)]
            w=pre+w
            if (w,a) in seen:continue
            seen.add((w,a))
            t=play(identity,trits(a))
            x=mul(play(solved,w),t)
            b,r=tails[mul(inv(edge(x)),edge(v))]
            back=mul(bytes(v),inv(mul(b,r)))
            h,g=lookup[palette(x)]
            k,l=lookup[palette(back)]
            counts['routes']+=1
            if h is not k:continue
            for s in h:
                u=mul(mul(inv(g),s),l)
                bits=data[code(mul(t,u))]
                d=len(w)+next(i for i in range(12) if i==11 or (bits>>(81*i+a))&1)
                root=mul(x,u)
                dest=mul(mul(root,b),r)
                require(dest[24:36]+palette(dest)==y,'Y')
                z=mul(dest,undo[dest[:24]])
                shift=mul(mul(inv(r),mul(b,r)),undo[dest[:24]])
                require(mul(mul(root,r),shift)==z,'transport')
                offers=groups[j,z]
                if d<offers.get(shift,99):provenance[j,z,shift]=(w,mul(t,u),r)
                offers[shift]=min(d,offers.get(shift,99))
                sources[j,z].add((play(identity,w),a))
                counts['raw']+=1
    print('setup,scan',setup-start,perf_counter()-setup,counts)
    print('Y touched',len({j for j,z in groups}),'keys',len(groups),'untouched',len(ys)*369600-len(groups))
    print('multiplicity',Counter(map(len,groups.values())),'mincost',Counter(min(v.values()) for v in groups.values()))
    print('multi',Counter(tuple(sorted(v.values())) for v in groups.values() if len(v)>1).most_common(10))
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
    def swap(p):return mul(mul(flip,p),flip)
    require({swap(moves[i]) for i in B}=={moves[i] for i in A},'swap')
    tr=[play(identity,trits(i)) for i in range(81)]
    rank={edge(t):i for i,t in enumerate(tr)}
    rows={p[:24]:data[code(p)] for p in bank(A)}
    full=(1<<81)-1
    def ball(c,d):return full if d<=12 else (rows[c]>>(81*(23-d)))&full
    def volume(d):return sum(HIST[:24-d])
    def gain(d,e,r):
        # At first-arrival coordinates h, the second requires r*h.
        perm=[rank[edge(mul(r,t))] for t in tr]
        chunks=defaultdict(int)
        for i,j in enumerate(perm):chunks[i-j]|=1<<j
        def shift(v):
            if v==full or not v:return v
            return sum(((v&m)<<k if k>=0 else (v&m)>>-k) for k,m in chunks.items())
        require(all(shift(1<<j)==1<<i for i,j in enumerate(perm)),'trit order')
        return sum((shift(ball(mul(r[:24],c),e))&~ball(c,d)).bit_count() for c in rows)
    closed=set()
    report=Counter()
    templates={}
    for key,v in groups.items():
        offers=sorted((d,p) for p,d in v.items())
        d,a=offers[0]
        report['first']+=volume(d)
        if d<=12:closed.add(key)
        if d<=12:report['single_closed']+=1
        if len(v)==1:continue
        require(len(v)==2,'two offers')
        e,b=offers[1]
        r=swap(mul(b,inv(a)))
        template=(d,e,r)
        if template not in templates:templates[template]=gain(d,e,r)
        extra=templates[template]
        require(0<=extra<=min(volume(e),933120-volume(d)),'gain')
        report['extra']+=extra
        report['mixed_source']+=len(sources[key])>1
        report['mixed_edge']+=edge(r)!=edge(identity)
        if d>=15:report['late_pairs']+=1
        if d>12 and volume(d)+extra==933120:
            closed.add(key)
            report['new_closed']+=1
            report['late_closed']+=d>=15
    report['uncovered']=len(ys)*369600*933120-report['first']-report['extra']
    print('templates',len(templates),report,'total seconds',perf_counter()-start)
    if len(sys.argv)>2:
        from model import frames,undo as reverse
        from extend23 import check
        from functools import cache
        @cache
        def price(p):
            a=rank[edge(p)]
            return next(i for i in range(12) if i==11 or rows[p[:24]]>>(81*i+a)&1)
        @cache
        def recover(p):
            if p==identity:return ()
            for m in (*A,*(a+8 for a in A)):
                nxt=mul(p,moves[m])
                if price(nxt)<price(p):return recover(nxt)+(m^8,)
            raise ValueError('descent')
        def number(z):
            return int(''.join(str(A.index(z[i]-36)) for i in range(36,60) if i not in sites),4)
        out=[]
        for (j,z),v in groups.items():
            for shift,d in v.items():
                w,p,r=provenance[j,z,shift]
                head=list(w)+list(recover(p))
                word=[moves.index(mul(mul(inv(r),moves[m]),r)) for m in head]
                frame=mul(solved,r)
                y=play(frame,word)
                require(len(word)==d and mul(y,shift)==z and check(y,reverse(word))==frame,'dual')
                out.append((j,number(z),int((j,z) in closed),frames.index(frame),''.join(format(m,'x') for m in word),y.hex(),z.hex()))
        prior=set()
        wanted={(j,number(z)):z for j,z in groups}
        trits_b={edge(play(identity,btrits(i))):play(identity,btrits(i)) for i in range(81)}
        seen=0
        for line in Path(path).with_suffix('.cert').read_text().splitlines():
            i,t=line.split()
            if len(t)<9:
                k=int(i),int(t)
                prior.add(k)
            elif k in wanted:
                y=play(frames[int(i)],[int(c,16) for c in t])
                dest=mul(y,trits_b[mul(inv(edge(y)),edge(wanted[k]))])
                require(mul(dest,undo[dest[:24]])==wanted[k],'physical overlap')
                seen+=1
        require(len(prior)==36472 and len(wanted)==len(groups),'keys')
        Path(sys.argv[2]).write_text(''.join('\t'.join(map(str,row))+'\n' for row in sorted(out)))
        print('prior hits',len(prior & wanted.keys()),'replays',seen,'closed overlap',sum((j,number(z)) in prior for j,z in closed),'elapsed',perf_counter()-start)
if __name__=='__main__':main(sys.argv[1])
