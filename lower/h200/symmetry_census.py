"""Exact stabilizer strata for all FTO bodies and full states, by subgroup inversion."""
from collections import Counter
from functools import cache
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from body_census import A,B,fixed_centres
from coverage_probe import selected_bodies
from model import corner_tree,group_actions,identity,require,solved,step,tables
from pair_minimum import write_actions

HERE=Path(__file__).resolve().parent
GROUP=group_actions()
UNIT=frozenset([0])
PALETTE={j:sorted({solved[i] for i in part}) for part in [A,B] for j in part}
INDEX={g:i for i,g in enumerate(GROUP)}


@cache
def mul(i,j):
    p,c=GROUP[i]
    q,d=GROUP[j]
    return INDEX[step(p,q),step(d,c)]


@cache
def lattice(H):
    sub=[UNIT]
    seen=set(sub)
    for K in sub:
        for a in H-K:
            gens=(*K,a)
            todo=list(K)
            generated=set(K)
            for b in todo:
                for g in gens:
                    x=mul(b,g)
                    if x not in generated:
                        todo.append(x)
                        generated.add(x)
            G=frozenset(generated)
            require(G<=H,'not a subgroup')
            if G not in seen:
                seen.add(G)
                sub.append(G)
    return sorted(sub,key=len,reverse=True)


@cache
def fixed_rows(a):
    if a==0: return frozenset(corner_tree())
    p,c=GROUP[a]
    lookup=c.ljust(256,b'\0')
    from operator import itemgetter
    pull=itemgetter(*p[:24])
    return frozenset(x for x in corner_tree() if bytes(pull(x)).translate(lookup)==x)


@cache
def corners(K):
    return len(frozenset.intersection(*(fixed_rows(a) for a in K)))


@cache
def centres(K):
    if len(K)==1: return 369600**2
    if len(K)==2: return fixed_centres(*GROUP[next(iter(K-UNIT))])
    # Each orbit is determined by its first colour. An inconsistent
    # transporter or a wrong palette invalidates the entire choice.
    remaining=A|B
    dp=Counter({(0,)*8:1})
    while remaining:
        j=min(remaining)
        sites={GROUP[a][0][j] for a in K}
        remaining-=sites
        choices=[]
        for color in PALETTE[j]:
            assignment={GROUP[a][0][j]:GROUP[a][1].index(color) for a in K}
            if not all(GROUP[a][1][assignment[GROUP[a][0][j]]]==color for a in K):
                continue
            if any(b not in PALETTE[i] for i,b in assignment.items()): continue
            count=Counter(assignment.values())
            choices.append(tuple(count[i] for i in range(36,44)))
        nxt=Counter()
        for frequency,n in dp.items():
            for use in choices:
                total=tuple(a+b for a,b in zip(frequency,use))
                if max(total)<=3: nxt[total]+=n
        dp=nxt
    return dp[(3,)*8]


def invert(H, fixed):
    exact={}
    for K in lattice(H):
        v=fixed(K)-sum(n for J,n in exact.items() if K<J)
        require(v>=0,'negative stabilizer count')
        exact[K]=v
    require(sum(exact.values())==fixed(UNIT),'inversion partition')
    return exact


def edge_groups():
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'edges'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'pair_minimum.cpp'),'-o',str(exe)],check=True)
        with (Path(tmp)/'actions').open('w+') as f:
            write_actions(f)
            f.seek(0)
            output=subprocess.check_output([exe,'--edge-census'],stdin=f,text=True)
    groups=Counter()
    for line in output.splitlines():
        e,k=line.split()
        if k=='1':
            groups[UNIT]+=1
            continue
        edge=bytes(int(x,16)+24 for x in e)
        H=frozenset(a for a,(p,c) in enumerate(GROUP)
                    if all(c[edge[p[j]-24]]==edge[j-24] for j in range(24,36)))
        require(len(H)==int(k),'edge stabilizer mismatch')
        groups[H]+=1
    require(sum(groups.values())==416888 and
            sum(n*(576//len(H)) for H,n in groups.items())==239500800,'edge census')
    return groups


def orbits(counts):
    require(all(n*k%576==0 for k,n in counts.items()),'nonintegral orbit count')
    return {k:n*k//576 for k,n in sorted(counts.items()) if n}


def census():
    tables()
    require(GROUP[0]==(identity,identity),'identity')
    edges=Counter()
    bodies=Counter()
    states=Counter()
    for H,n in edge_groups().items():
        edges[len(H)]+=n
        weight=n*(576//len(H))
        for K,m in invert(H,centres).items():
            bodies[len(K)]+=weight*m
        for K,m in invert(H,lambda K:centres(K)*corners(K)).items():
            states[len(K)]+=weight*m
    require(sum(bodies.values())==32716805603328000000 and
            sum(states.values())==32716805603328000000*11520,'oriented totals')
    body_classes,state_classes=orbits(bodies),orbits(states)
    require(sum(body_classes.values())==56800010473823856 and
            sum(state_classes.values())==654336112126691174304,'Burnside cross-check')
    old,selected=selected_bodies()
    manifest=json.loads((HERE/'results/neighbors-20261231/manifest.json').read_text())
    all_bodies=selected|{bytes.fromhex(row['body']) for row in manifest['certificates']}
    extra=HERE/'results/solved-body.txt.gz'
    if extra.exists():
        from solved_body import checked_solved_body
        checked_solved_body(extra)
        all_bodies.add(solved[24:])
    done=Counter()
    known=Counter()
    seen=set()
    for b in all_bodies:
        x=solved[:24]+b
        images=[step(c,step(x,p[24:])) for p,c in GROUP]
        key=min(images)
        require(key not in seen,'overlapping families')
        seen.add(key)
        H=frozenset(a for a,y in enumerate(images) if y==b)
        require(len(set(images))*len(H)==576,'body orbit')
        done[len(H)]+=1
        for K,m in invert(H,corners).items():
            known[len(K)]+=m*(576//len(H))
    require(len(seen)==old+8+int(extra.exists()) and sum(known.values())==(100857600+11520*int(extra.exists()))*12,'selected totals')
    return dict(edge_classes_by_stabilizer=dict(sorted(edges.items())),
                body_classes_by_stabilizer=body_classes,
                full_state_classes_by_stabilizer=state_classes,
                covered_body_classes_by_stabilizer=dict(sorted(done.items())),
                covered_full_state_classes_by_stabilizer=orbits(known),
                remaining_body_classes_by_stabilizer={k:v-done[k] for k,v in body_classes.items()},
                remaining_full_state_classes_by_stabilizer={k:v-orbits(known).get(k,0)
                                                           for k,v in state_classes.items()})


if __name__=='__main__':
    print(json.dumps(census(),indent=2))
