"""Same-edge, same B-palette collisions via a corner conjugacy test."""
from global_checker_pair_separation import *
from global_checker_rectangle_membership import bank,inv,identity,palette,step,tags,sites
from time import perf_counter

S=sorted(x for pair in PAIRS for x in pair)
def mul(p,q):return q.translate(p+bytes(256-len(p)))
def table():
    bg=bank(B)
    slots={bytes(p[i] for i in S):p[:24] for p in bg}
    require(len(slots)==11520,'faithful B site action')
    classes={}
    gen=[moves[i][:24] for i in B]
    for c in slots.values():
        if c in classes:continue
        q=[c]
        classes[c]=c
        for v in q:
            for f in gen:
                z=mul(mul(inv(f),v),f)
                if z not in classes:
                    classes[z]=c
                    q.append(z)
    require(len(classes)==11520,'conjugation closure')
    require(all(g[:24] in classes for g in bank(A)),'common corner group')
    return slots,classes

def transports(x,y,slots):
    # Every B transporter permutes the six unordered pairs.
    todo=[]
    for i,j in PAIRS:
        todo.append([(a,b) for u,v in PAIRS for a,b in [(u,v),(v,u)] if x[a]==y[i] and x[b]==y[j]])
    for images in product(*todo):
        order=dict(zip((a for pair in PAIRS for a in pair),(b for pair in images for b in pair)))
        c=slots.get(bytes(order[i] for i in S))
        if c is not None:yield c

def assess(audit=False):
    start=perf_counter()
    pinned,buckets=scan()
    slots,classes=table()
    selected={}
    for k,rows in buckets.items():
        for pair,w in rows.items():
            x=play(identity,list(w[:3])+trits(w[3]))
            s=step(solved,x)
            selected[k,pair]=[(w,x,s)]
    controls={}
    counts=Counter()
    extra=[]
    for w in product(B+tuple(x+8 for x in B),repeat=3):
        for a in range(81):
            x=play(identity,list(w)+trits(a))
            s=step(solved,x)
            k=signature(s)
            if k not in pinned:continue
            cluster=selected[k,key(s)]
            if s[24:36]!=cluster[0][2][24:36] or palette(s)!=palette(cluster[0][2]):continue
            if any(s==y for _,_,y in cluster):continue
            require(len(set(marks(s)))==12,'injective marks')
            for v,z,y in cluster:
                require(v[3]==a,'same offset')
                d=mul(inv(z[:24]),x[:24])
                ts=list(transports(y,s,slots))
                possible=any(classes[t]==classes[d] for t in ts)
                controls.setdefault((possible,bool(ts)),(y,s,d,ts))
                if possible:
                    counts['possible']+=1
                    break
            else:
                counts['accepted']+=1
                extra.append((cluster[0][0],(*w,a),len(ts)))
                cluster.append(((*w,a),x,s))
    print(counts,len(set(classes.values())),extra[:4],perf_counter()-start)
    if audit:
        check(controls,classes)
        print('audit elapsed',perf_counter()-start)
    return selected
def check(controls,classes):
    a,b=bank(A),bank(B)
    require(all(all(p[i]==i for i in S) for p in a),'A coordinates')
    require(all(all(p[i]==i for i in sites) for p in b),'B coordinates')
    require(len({p[:24] for p in a})==len({p[:24] for p in b})==11520,'corner group')
    require(any(k[0] for k in controls) and (False,True) in controls,'mixed controls')
    for (possible,_),(y,s,d,ts) in controls.items():
        require(len(set(marks(s)))==12,'marks')
        # Independent of the class calculation: reconstruct B from the
        # twelve visible ordered corner tags, then compare all 60 sites.
        lookup={tuple(tags(p)):p for p in b}
        hits=0
        for g in a:
            u,v=step(y,g),step(s,g)
            lut=dict(zip(tags(u),tags(identity)))
            action=lookup[tuple(lut[tag] for tag in tags(v))]
            hits+=step(u,action)==v
        predicted=sum(classes[t]==classes[d] for t in ts)*11520//Counter(classes.values())[classes[d]]
        require(hits==predicted and bool(hits)==possible,'physical intersection')
        print('transporters',len(ts),'full intersections',hits)

if __name__=='__main__':assess(True)
