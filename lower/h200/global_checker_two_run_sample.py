"""Small fixed-edge overlap audit. No sampling extrapolation."""
from collections import defaultdict, Counter
import json, random, time
from global_checker_shared180 import edge, compose, actions, inv, trits, btrits
from global_checker_rectangle_data import A,B
from model import frames, allow, moves, identity, play, require, undo
from extend23 import check

target=bytes.fromhex('0001080904050b0a02030706')
sides=[A,B]
groups=[actions(trits),actions(btrits)]

def short(faces):
    bank=defaultdict(list)
    d={identity:()}
    q=[identity]
    for p in q:
        w=d[p]
        bank[edge(p)].append((p,w))
        if len(w)==6:continue
        for m in faces+tuple(i+8 for i in faces):
            y=moves[m].translate(p+bytes(196))
            if y not in d:
                d[y]=w+(m,)
                q.append(y)
    require(Counter(map(len,d.values()))==dict(enumerate([1,8,48,288,1728,9896,51808])),'bfs')
    return bank

def sample(s,length=12):
    lookup=defaultdict(list)
    for a,x in enumerate(groups[s]):
        for b,y in enumerate(groups[1-s]):
            src=compose(target,inv(compose(x,y)))
            for f,r in enumerate(frames):
                lookup[compose(inv(edge(r)),src)].append((f,a,b))
    rng=random.Random(255571+s)
    nxt=[[j for j in range(16) if allow[i*16+j]] for i in range(16)]
    end=[[j for j in nxt[i] if j%8 in sides[1-s] and allow[j*16+i]] for i in range(16)]
    em=list(map(edge,moves))
    for trial in range(1000000):
        w=[rng.randrange(16)]
        for _ in range(length-2):w.append(rng.choice(nxt[w[-1]]))
        w.append(rng.choice(end[w[-1]]))
        e=bytes(range(12))
        for m in w:e=compose(e,em[m])
        for f,a,b in lookup.get(e,()):
            yield trial,tuple(w),f,a,b

def main():
    start=time.monotonic()
    banks=list(map(short,sides))
    setup=time.monotonic()
    seen=set()
    rows=[]
    for s in range(2):
        for trial,w,f,a,b in sample(s):
            x=play(frames[f],w)
            left=banks[s][groups[s][a]]
            right=banks[1-s][groups[1-s][b]]
            flags={}
            raw=0
            for p,u in left:
                l=p.translate(x+bytes(196))+bytes(196)
                for q,v in right:
                    mask=int(len(u)<=5)+2*int(len(v)<=5)
                    if not mask:continue
                    y=q.translate(l)
                    if raw%8192==0:
                        require(edge(y)==target and y==play(frames[f],w+u+v),'target')
                        check(y,undo(w+u+v))
                    flags[y]=flags.get(y,0)|mask
                    raw+=1
            counts=Counter(flags.values())
            old=len(seen)
            seen.update(flags)
            rows.append(dict(side=s,trial=trial,opening=''.join(format(m,'x') for m in w),
                frame=f,a=a,b=b,products=raw,only56=counts[1],only65=counts[2],
                both=counts[3],union=len(flags),added=len(seen)-old))
            if len(rows)==4*(s+1):break
    require(len(rows)==8 and all(edge(y)==target for y in seen),'panel')
    print(json.dumps(dict(edge=target.hex(),rows=rows,distinct=len(seen),
        setup=setup-start,scan=time.monotonic()-setup),indent=2))
if __name__=='__main__':main()
