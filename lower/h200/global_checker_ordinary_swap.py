"""Targeted ≤6 labelled right-coset replacements on ordinary arrivals."""
from global_checker_all_stripes import *
from family_wave_mixed_incidence_verify import components
from model import frames,undo
from extend23 import check
from collections import defaultdict
import gzip

def run():
    start=perf_counter()
    core,trit=components(B)
    back={p[:24]:inv(p) for p in core}
    triples=[tuple(j for j in range(24,36) if moves[f][j]!=j) for f in B]
    index={tuple(t[g[0]] for g in triples):t for t in trit}
    def key(p):
        q=mul(p,back[p[:24]])
        return mul(q,index[tuple(min(g,key=q.__getitem__) for g in triples)])
    blocks=defaultdict(dict)
    wanted=set()
    left=[()]+[(m,) for m in range(16)]
    def asks(w):
        for n in range(1,7):
            p=play(identity,w[-n:])
            for pre in left:
                yield n,p,pre,key(play(identity,list(undo(list(pre)))+list(w[-n:])))
    with gzip.open('results/global-ordinary184/arrivals.tsv.gz','rt') as f:
        for l in f:
            j,x,closed,i,t,y,z=l.split()
            w=tuple(int(c,16) for c in t)
            if int(closed):continue
            blocks[j,x][bytes.fromhex(y)]=(int(i),w)
            for _,_,_,k in asks(w):wanted.add(k)
    catalog=defaultdict(dict)
    control=(3,4,6,2)
    for _,_,_,k in asks(control):wanted.add(k)
    def visit(p,w):
        if not w or w[-1]%8 in A:
            k=key(p)
            if k in wanted:catalog[k][p]=min(catalog[k].get(p,w),w,key=len)
        if len(w)==5:return
        for m in range(16):
            if w and (w[-1]%8==m%8 or (m%8 in A and mul(moves[m],moves[w[-1]])==mul(moves[w[-1]],moves[m]))):continue
            visit(mul(p,moves[m]),w+(m,))
    visit(identity,())
    blocks["control"]={play(solved,control):(0,control)}
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')
    prices={v%(1<<48):v>>160 for v in shell()}
    rank={edge(play(identity,trits(i))):i for i in range(81)}
    def price(h):
        a=mul(mul(flip,h),flip)
        bits=prices[code(a)]
        i=rank[edge(a)]
        return next(d for d in range(12) if d==11 or bits>>(81*d+i)&1)
    stats=Counter()
    for name,bucket in blocks.items():
        fresh={}
        for y,(i,w) in bucket.items():
            for n,p,pre,k in asks(w):
                for tailv in catalog.get(k,{}).values():
                    v=pre+tailv
                    q=play(identity,v)
                    if p==q:continue
                    h=mul(inv(p),q)
                    require(key(h)==identity or key(h)==key(identity),'relative')
                    if len(v)>=n+price(h):continue
                    z=mul(y,h)
                    if z in bucket:continue
                    tail=w[:-n]+v
                    if z not in fresh or len(fresh[z][1])>len(tail):fresh[z]=i,tail
        for z,(i,w) in fresh.items():
            require(play(frames[i],w)==z and check(z,undo(list(w)))==frames[i],'physical')
        if name=='control':
            require(play(solved,(4,3,6,2)) in fresh,'planted')
        else:stats[len(bucket),len(fresh)]+=1
    print(len(wanted),stats,'seconds',perf_counter()-start)
if __name__=='__main__':run()
