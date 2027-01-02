"""Costed B-run substitutions and active-centre join on reverse3 routes."""
from global_checker_all_stripes import *
from model import frames,undo
from extend23 import check,rename,group_actions
from pathlib import Path
from collections import defaultdict
from itertools import combinations

def run(path,cap):
    start=perf_counter()
    active=bytes(i for i in range(36,60) if i not in sites)
    e=bytes(24+i for i in (6,3,1,4,2,7,5,0,10,8,9,11))
    if '--inverse' in sys.argv:e=bytes(24+i for i in inv(bytes(j-24 for j in e)))
    target=solved[:24]+e+solved[36:]
    targets=[target]
    for tri in combinations(active,3):
        if len({target[i] for i in tri})!=3:continue
        if any(i%3!=0 for i in tri):continue
        for k in (1,2):
            y=bytearray(target)
            for j,i in enumerate(tri):y[i]=target[tri[(j+k)%3]]
            targets.append(bytes(y))
    require(len(set(targets))==9,'neighbours')
    analyse='--by-first' in sys.argv
    if analyse:targets=[target]
    groups=defaultdict(set)
    pool=defaultdict(list)
    frontier=[identity]
    words={identity:()}
    for p in frontier:
        w=words[p]
        pool[edge(p)].append((len(w),p,inv(p)))
        if len(w)==cap:continue
        for m in (*B,*(i+8 for i in B)):
            q=mul(p,moves[m])
            if q not in words:
                frontier.append(q)
                words[q]=w+(m,)
    def layers(w):
        runs=[[]]
        turns=[]
        for m in w:
            if m%8 in A:
                turns.append(m)
                runs.append([])
            else:runs[-1].append(m)
        require(len(turns)==3,'three')
        return turns,[edge(play(identity,r)) for r in runs]
    def pairs(i,j,limit):
        for d,p,b in pool[i]:
            for f,q,c in pool[j]:
                if d+f>limit:break
                yield d+f,p,q,b,c
    best={}
    counts=Counter()
    setup=perf_counter()
    for line in Path(path).read_text().splitlines():
        _,j,n,s=line.split()
        w=tuple(int(c,16) for c in s)
        prefix=w[:int(n)]
        turns,(a,b,c,d)=layers(w[int(n):])
        bucket=groups[turns[0]]
        x=play(frames[int(j)],prefix)
        limit=20-len(prefix)
        l=min(limit//2,cap)
        r=min(limit-l,cap)
        if '--uneven' in sys.argv:
            l,r=8,8
        shifts=[]
        for m in turns:
            opp,=[g for g in B if mul(moves[m],moves[g])==mul(moves[g],moves[m])]
            shifts.append([edge(identity),edge(moves[opp]),edge(moves[opp+8])])
        hits=0
        for mid in shifts[1]:
            table=defaultdict(list)
            for first in shifts[0]:
                aa=mul(a,first)
                bb=mul(mul(inv(first),b),mid)
                for t,p,q,_,_ in pairs(aa,bb,l):
                    z=mul(mul(mul(mul(x,p),moves[turns[0]]),q),moves[turns[1]])
                    table[mul(z,active)].append((t,p,q))
                    counts['left']+=1
            for last in shifts[2]:
                cc=mul(mul(inv(mid),c),last)
                dd=mul(inv(last),d)
                for t,u,v,iu,iv in pairs(cc,dd,r):
                    perm=mul(mul(mul(iv,moves[turns[2]^8]),iu),active)
                    counts['right']+=1
                    for dest in targets:
                        for cost,p,q in table.get(mul(dest,perm),()):
                            if cost+t>limit:continue
                            h=prefix+words[p]+(turns[0],)+words[q]+(turns[1],)+words[u]+(turns[2],)+words[v]
                            y=play(frames[int(j)],h)
                            require(y[24:]==dest[24:] and len(h)<=23,'physical')
                            hits+=1
                            if analyse:bucket.add(y)
                            if y not in best or len(h)<len(best[y]):best[y]=h
        counts['raw']+=hits
        counts['productive']+=bool(hits)
    print('direct', [sum(x[24:]==y[24:] for x in best) for y in targets])
    bodies={y[24:] for y in targets}
    for p,c in group_actions():
        if p==identity and c==identity:continue
        if mul(c,mul(target,p))[24:36]!=e:continue
        if analyse:
            for v in groups.values():v.update(mul(c,mul(x,p)) for x in list(v))
        for y,h in list(best.items()):
            z=mul(c,mul(y,p))
            if z[24:] not in bodies:continue
            if z not in best or len(h)<len(best[z]):best[z]=tuple(rename(p,h))
    if analyse:
        ids=(*A,*(a+8 for a in A))
        seen=set()
        for i in ids:
            others=set().union(*(groups[j] for j in ids if j!=i))
            print('first',i,len(groups[i]),len(groups[i]-others),len(groups[i]-seen))
            seen.update(groups[i])
        require(seen==set(best),'union')
    for y,h in best.items():check(y,undo(list(h)))
    print('with paired images',[sum(x[24:]==y[24:] for x in best) for y in targets])
    if target in best:print('solved corners', ''.join(format(i,'x') for i in undo(list(best[target]))))
    print('setup',setup-start,'elapsed',perf_counter()-start,counts,'distinct',len(best),'lengths',Counter(map(len,best.values())))
    if len(sys.argv)>2:
        Path(sys.argv[2]).write_text(''.join(y.hex()+'\t'+''.join(format(i,'x') for i in undo(list(h)))+'\n' for y,h in sorted(best.items())))
if __name__=='__main__':run(sys.argv[1],7)
