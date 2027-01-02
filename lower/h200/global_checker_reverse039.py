"""Backward inactive-palette eligibility, all frames and B offsets, two A interruptions."""
from global_checker_all_stripes import *
from global_checker_rectangle_membership import palette,btrits
from model import frames,allow,group_actions
from pathlib import Path
from collections import defaultdict

def run():
    start=perf_counter()
    labels=[table(c[:60]) for p,c in group_actions() if p==identity]
    require({solved.translate(c) for c in labels}==set(frames),'goal labels')
    canon={v:next(c for c in labels if c[v]==24) for v in range(24,36)}
    require(len({c[24] for c in labels})==12,'regular')
    def key(y):return y.translate(canon[y[0]])
    zone=bytes(range(24,36))+bytes(sites)
    def red(p):return bytes(zone.index(p[i]) for i in zone)
    acts=[red(m) for m in moves]
    cut=mul(solved,zone)
    starts=defaultdict(list)
    all5=set()
    all4=set()
    def visit(x,w):
        all5.add(key(x))
        if len(w)<5:all4.add(key(x))
        if not w or w[-1]%8 in A:starts[key(x)].append(w)
        if len(w)==5:return
        for m,p in enumerate(acts):
            if w and not allow[16*w[-1]+m]:continue
            visit(mul(x,p),w+(m,))
    visit(cut,())
    # For unrestricted intervening B, every initial trailing B can be absorbed.
    ts=[red(play(identity,btrits(i))) for i in range(81)]
    set_ts=set(ts)
    invts=list(map(inv,ts))
    btrits_tuple=[tuple(btrits(i)) for i in range(81)]
    mid=play(identity,(0,3,9))
    targets=[bytes.fromhex(l.split()[2]) for l in Path('results/global-ordinary184/ordinary.tsv').read_text().splitlines()]
    known=[]
    for i in range(12):
        w=(i,1,0,5,2)
        y=mul(mul(mul(play(frames[i],w),zone),ts[i]),red(mid))
        targets.append(mul(y,ts[80-i]))
        known.append((64+i,i,80-i))
    from itertools import product
    # All three choices of which label on the first edge triple becomes 24.
    rings=[tuple(i for i in range(12) if acts[m][i]!=i) for m in B]
    first=next(g for g in rings if 0 in g)
    offsets={tuple(t[g[0]] for g in rings):t for t in ts}
    def normalize(x):
        return mul(x,offsets[tuple(min(g,key=x.__getitem__) for g in rings)])
    index=set()
    for x in starts:
        for j in first:index.add(normalize(x.translate(canon[x[j]])))
    fs=(*A,*(m+8 for m in A))
    require(all(mul(t,u) in set_ts for t in ts for u in ts),'T group')
    # Right T cosets of inverse suffixes. This folds every exact projected
    # duplication, including commuting opposite turns, without assuming which.
    def suffixes(wide):
        pool={}
        for a,b in product(fs,repeat=2):
            for r in btrits_tuple:
                if not wide and len(r)>1:continue
                mid=(a,)+r+(b,)
                back=inv(red(play(identity,mid)))
                for k,t in enumerate(invts):
                    p=mul(t,back)
                    pool.setdefault(normalize(p),(p,k,mid))
        return pool
    short=suffixes(False)
    wide=suffixes(True)
    require(short.keys()<=wide.keys(),'inclusion')
    wide.update(short)
    print('inverse suffix cosets',len(short),len(wide))
    population=239500800*369600//81
    print('all5',len(all5))
    # Independent projected BFS with all sixteen moves, no grammar.
    reach={key(cut)}
    for depth in range(1,6):
        reach.update({key(mul(x,m)) for x in reach for m in acts})
        if depth==4:require(reach==all4,'BFS4')
    require(reach==all5,'BFS5')
    require(len(set_ts)==81 and all(acts[i] in set_ts for i in (*B,*(b+8 for b in B))),'B projection')
    labels60={c[:60] for c in labels}
    require(all(mul(c[:60],d[:60]) in labels60 for c in labels for d in labels),'labels')
    # Output T cosets in forward order, independently constructed by the set
    # of all signed A turns (inverse closed) and T (inverse closed).
    forward={normalize(mul(mul(mul(t,acts[a]),s),acts[b]))
             for t in ts for a in fs for s in ts for b in fs}
    require(forward==wide.keys(),'forward quotient')
    # If a prefix has length six after stripping trailing B, its last
    # turn is A. Count only new projected states per axis. Earlier states
    # are already handled. A commuting B can also move past the last A.
    upper=len(starts)
    mass=Counter(x[:12] for x in starts)

    for a in A:
        opp,=[b for b in B if mul(moves[a],moves[b])==mul(moves[b],moves[a])]
        redundant={key(mul(x,acts[m])) for x in all4 for m in (opp,opp+8)}
        new={key(mul(x,acts[m])) for x in all5-all4-redundant for m in (a,a+8)}
        new-=all5
        print('new axis',a,len(new))
        upper+=len(new)
        mass.update(x[:12] for x in new)
    for size in (len(starts),upper):
        print('Y upper',size*len(wide)*12,'proportion',size*len(wide)*12/population)
    # Same edge on both sides under an involutive checkerboard swap.
    swap,lab=next((p,table(c)) for p,c in group_actions() if p[36] in sites and
                  apply(solved,(p,table(c)))==solved and inv(p)==p and edge(p)==bytes.fromhex('040506070001020308090a0b'))
    require({mul(mul(swap,moves[m]),swap) for m in A}=={moves[m] for m in B} or
            {mul(mul(swap,moves[m]),swap) for m in A}=={moves[m+8] for m in B},'interchange')
    require({apply(f,(swap,lab)) for f in frames}==set(frames),'goals')
    e=bytes(24+i for i in (6,3,1,4,2,7,5,0,10,8,9,11))
    require(sum(a>b for i,a in enumerate(e) for b in e[i+1:])%2==0,'even')
    require(mul(e,edge(swap)).translate(lab)==e,'edge fixed')
    # A fixed requested edge and a fixed suffix select at most one goal
    # frame for each normalized prefix because the edge label action is free.
    backwards=Counter(inv(s[:12]) for s in forward)
    cap=0
    for t in ts:
        first=mul(e,t[:12])
        for b,n in backwards.items():
            cap+=n*mass[key(mul(first,b))]
    print('fixed edge',e.hex(),'distinct inverse edge maps',len(backwards),'cap',cap,'holes',max(0,369600-cap)**2*11520)
    require(cap==186115,'edge cap')
    require(set(swap[i] for i in sites)==set(range(36,60))-set(sites),'palette swap')
    require(len({t[:12] for t in ts})==81,'T free edges')
    # Independent edge prefilter without commuting reductions or short rows.
    projected5={x[:12] for x in reach}
    edge6=projected5|{key(mul(x,acts[m][:12])) for x in projected5 for m in fs}

    require(all(acts[m]==mul(acts[m^8],acts[m^8]) for m in fs),'pad single')
    example=solved[:24]+e+solved[36:]
    require(apply(example,(swap,lab))==example,'full fixed example')
    wanted=mul(example,zone)
    inverse_forward=list(map(inv,forward))
    example_pass=False
    for t in ts:
        y=mul(wanted,t)
        for s in inverse_forward:
            x=mul(y,s)
            if key(x[:12]) not in edge6:continue
            if key(x) in all5 or any(key(mul(x,acts[m])) in all5 for m in fs):
                example_pass=True
                break
        if example_pass:break
    require(not example_pass,'fixed edge obstruction')
    print('solved palettes projected pass',example_pass)
    small=Counter()
    report=set()
    counts=Counter()
    hits=set()
    scan=perf_counter()
    matches=0
    for j,y in enumerate(targets):
        for sig0,(p,k,mid) in wide.items():
            x=mul(y,p)
            if normalize(key(x)) not in index:continue
            matches+=1
            found=False
            for i,s in enumerate(invts):
                v=mul(x,s)
                for w in starts.get(key(v),()):
                    f=next(f for f in frames if mul(play(f,w),zone)==v)
                    z=mul(play(f,w+btrits_tuple[i]+mid+btrits_tuple[k]),zone)
                    require(z==y,'forward')
                    hits.add(j)
                    found=True
                    if j<64:
                        counts[j]+=1
                        small[j]+=int(sig0 in short)
                        report.add((j,frames.index(f),''.join(format(t,'x') for t in w) or '-',i,''.join(format(t,'x') for t in mid),k))
            require(found,'index')
    require(all(j in hits for j,_,_ in known),'planted')
    require({j for j in small if small[j]}=={37,42},'narrow regression')
    if len(sys.argv)>1:
        Path(sys.argv[1]).write_text(''.join(' '.join(map(str,v))+'\n' for v in sorted(report)))
    print('projected prefixes',len(starts),'all',sum(map(len,starts.values())),'index',len(index),'real',counts,'controls',len(known),'matches',matches,'setup',scan-start,'total',perf_counter()-start)
if __name__=='__main__':run()
