"""Search other lifts of the axis turn group to site/colour symmetries."""
from axis import rows,candidates
from model import group_actions,identity,step,solved,stabilizer,parity
from symmetric import orbit,realize
from itertools import product

def closure(gens):
    a=[(identity,identity)]
    seen=dict(a)
    for p,c in a:
        for q,b in gens:
            r,d=step(p,q),step(b,c)
            if r in seen:
                if seen[r]!=d: return []
            else:
                seen[r]=d
                a.append((r,d))
    return a

def subgroups(size):
    h=stabilizer('-')[0]
    if size in (8,16):
        h=[(p,c) for p,c in h if {p[0]//4,p[4]//4}=={0,1}]
    elif size not in (6,12,24):
        raise ValueError('unsupported order')
    todo=[frozenset(closure([]))]
    used=set(todo)
    for g in todo:
        if len(g)==size:
            yield sorted(g)
            continue
        for e in h:
            if e in g: continue
            k=frozenset(closure(list(g)+[e]))
            if size%len(k)==0 and k not in used:
                used.add(k)
                todo.append(k)

def lifts(h):
    gens=[]
    for e in h:
        if e not in closure(gens): gens.append(e)
    assert len(closure(gens))==len(h)
    for g in product(*[[(p,c) for p,c in group_actions() if p==q] for q,_ in gens]):
        a=closure(g)
        if a: yield a

def extra(size=16):
    seen=set()
    def mark(x):
        seen.update(step(c,step(x,p))[24:] for p,c in group_actions())
    for x in candidates(): mark(x)
    parts=[orbit(i) for i in (36,45)]
    for h in (h for group in subgroups(size) for h in lifts(group)):
        for e in rows(h,range(24,36)):
            if parity([e[i] for i in range(24,36)]): continue
            for a in rows(h,range(36,60)):
                if any(sorted(a[i] for i in part)!=sorted(solved[i] for i in part) for part in parts): continue
                x=solved[:24]+bytes((e|a)[j] for j in range(24,60))
                if x[24:] in seen: continue
                mark(x)
                w=realize(x)
                group,first=stabilizer(w)
                if size==12 and len(group)!=12: continue
                assert len(first)<=16 and len(group)>=size
                yield len(first),len(group),w

if __name__=='__main__':
    import sys
    for row in extra(int(sys.argv[1])): print(*row,flush=True)
