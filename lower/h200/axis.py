"""Enumerate legal noncorner rows fixed by the solved axis subgroup."""
from itertools import product
from model import (solved, parity, stabilizer, group_actions, step, require,
                   play, seconds, corner_tree, witness)
from symmetric import orbit, realize, make
from run import parse


def rows(g,sites):
    remaining=set(sites)
    pieces=[]
    while remaining:
        i=min(remaining)
        block={p[i] for p,c in g}
        remaining-=block
        choices=[]
        for label in sorted({solved[j] for j in sites}):
            assignment={p[i]:c.index(label) for p,c in g}
            if all(c[assignment[p[i]]]==label for p,c in g):
                choices.append(assignment)
        pieces.append(choices)
    for choice in product(*pieces):
        values={k:v for block in choice for k,v in block.items()}
        if sorted(values.values())==sorted(solved[i] for i in sites):
            yield values


def candidates():
    h=[(p,c) for p,c in stabilizer('-')[0] if {p[0]//4,p[4]//4}=={0,1}]
    require(len(h)==16,'axis subgroup')
    parts=[orbit(i) for i in (24,36,45)]
    used=set()
    for e,a in product(rows(h,range(24,36)),rows(h,range(36,60))):
        if parity([e[i] for i in parts[0]]):
            continue
        if any(sorted(a[i] for i in part)!=sorted(solved[i] for i in part)
               for part in parts[1:]):
            continue
        x=solved[:24]+bytes((e|a)[j] for j in range(24,60))
        if x[24:] in used:
            continue
        require(all(step(c,step(x,p))[24:]==x[24:] for p,c in h),'axis invariance')
        used.update(step(c,step(x,p))[24:] for p,c in group_actions())
        yield x


def catalog():
    for x in candidates():
        if x==solved:
            continue
        w=realize(x)
        group,first=stabilizer(w)
        require(first==(0,) and play(solved,parse(w))[24:]==x[24:],'bad body')
        yield w,len(group),len(seconds(w))


def current_images():
    x=play(solved,parse(make()))
    return {step(c,step(x,p))[24:] for p,c in group_actions()}


def export():
    from positive import convert, stickers32
    turns={convert.move(name):p for name,p in stickers32.moves().items()}
    skip=current_images()
    seen=set()
    for i,(w,n,k) in enumerate(catalog()):
        body=play(solved,parse(w))[24:]
        if body in skip:
            continue
        g=stabilizer(w)[0]
        for corner in sorted(corner_tree()):
            if not all(step(c,step(corner,p[:24]))==corner for p,c in g):
                continue
            x=stickers32.SOLVED
            for m in witness(parse(w),corner):
                x=step(x,turns[m])
            require(convert.project(x)==corner+body,'physical mismatch')
            for r in stickers32.frames():
                y=step(x,r)
                if convert.project(y)[:4]==solved[:4]:
                    require(y not in seen,'duplicate')
                    seen.add(y)
                    print(''.join(map(str,y)),i,corner.hex(),body.hex())
                    break
            else:
                raise ValueError('no frame')


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--export',action='store_true')
    if ap.parse_args().export:
        export()
    else:
        current=current_images()
        for i,(w,n,k) in enumerate(catalog()):
            body=play(solved,parse(w))[24:]
            print(i,n,k,body.hex(),len(w),'current' if body in current else '')
