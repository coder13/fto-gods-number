"""Burnside counts for the surviving projected families, including tied edge frames."""
from functools import cache
from math import isqrt
from pathlib import Path
import argparse,json,struct
from global_triples_audit import PARTS,COLORS,INDEX,TRIPLES,R
from model import group_actions,solved,require,step
from body_census import fixed_centres,cycles
from neighbor_seeds import transform_body

GROUP=group_actions()


@cache
def transport(g):
    p,c=GROUP[g]
    result=[]
    for s in (0,1):
        dest=int(p.index(PARTS[s][0]) in PARTS[1])
        cols=[COLORS[dest].index(c[j]) for j in COLORS[s]]
        masks=bytes(sum(1<<cols[k] for k in range(4) if v&(1<<k)) for v in range(16))
        loc=[PARTS[dest].index(p.index(j)) for j in PARTS[s]]
        for t in TRIPLES:
            result.append((dest*220+INDEX[tuple(sorted(loc[i] for i in t))],masks))
    return result


@cache
def fixed_rows(s,p,c):
    # Along each cycle of p, x[p[i]] must be the inverse colour of x[i].
    rows=[]
    sites=PARTS[s];palette=COLORS[s]
    parts=cycles(p,set(sites))
    chosen=[[] for _ in range(4)]
    def visit(j):
        if j==len(parts):
            rows.append(tuple(s*220+INDEX[tuple(sorted(t))] for t in chosen))
            return
        for a in palette:
            k=a;used=[]
            for slot in parts[j]:
                q=palette.index(k)
                if len(chosen[q])==3:break
                chosen[q].append(sites.index(slot))
                used.append(q)
                k=c.index(k)
            if len(used)==len(parts[j]) and k==a:visit(j+1)
            for q in reversed(used):chosen[q].pop()
    visit(0)
    return rows


def count(rows,t):
    return sum(1 for a,b,c,d in rows if t[a]&1 and t[b]&2 and t[c]&4 and t[d]&8)


def fixed(t,n,g):
    p,c=GROUP[g]
    if p[36] in PARTS[1]:
        # Assignment on one palette forces the other. Its consistency
        # condition is invariance under the square of the action.
        p,c=step(p,p),step(c,c)
        if all(p[j]==j for j in PARTS[0]) and all(c[j]==j for j in COLORS[0]):
            require(isqrt(n)**2==n,'exchanged sides must have equal counts')
            return isqrt(n)
        return count(fixed_rows(0,p,c),t)
    return count(fixed_rows(0,p,c),t)*count(fixed_rows(1,p,c),t)


def analyse(folder):
    entries=[row.split() for row in (folder/'edges').read_text().splitlines()]
    require(len(entries)==416888,'edge classes')
    stabilizers={}
    full=0
    for i,(key,h) in enumerate(entries):
        if h=='1':
            full+=369600**2
            continue
        e=bytes(24+int(a,16) for a in key)
        raw=e+solved[36:]
        gs=[g for g in range(1,576) if transform_body(raw,g)[:12]==e]
        require(len(gs)+1==int(h),'stabilizer count')
        stabilizers[i]=gs
        weight=369600**2+sum(fixed_centres(*GROUP[g]) for g in gs)
        require(weight%int(h)==0,'Burnside total')
        full+=weight//int(h)
    require(full==sum(json.loads((R/'symmetry-census.json').read_text())['body_classes_by_stabilizer'].values()),'reference')
    summary={'all_families':full,'nontrivial_edge_classes':len(stabilizers),'layers':{}}
    for d in (3,7,8,9,10,11):
        counts=[v for v, in struct.iter_unpack('=Q',(folder/f't{d}.counts').read_bytes())]
        require(len(counts)==len(entries),'coverage length')
        live=sum(counts)
        with (folder/f't{d}').open('rb') as f:
            for i,gs in stabilizers.items():
                n=counts[i]
                if not n:continue
                f.seek(440*i);t=f.read(440)
                weight=n
                for g in gs:
                    require(all(t[j]==masks[x] for x,(j,masks) in zip(t,transport(g),strict=True)),
                            'transport disagreement')
                    z=fixed(t,n,g)
                    require(z<=n,'too many fixed')
                    if n==369600**2:require(z==fixed_centres(*GROUP[g]),'unrestricted action')
                    weight+=z
                require(weight%(len(gs)+1)==0,'nonintegral')
                live+=weight//(len(gs)+1)-n
        summary['layers'][d]=dict(pass_families=live,excluded_from_suffix=full-live)
    return summary


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    print(json.dumps(analyse(p.parse_args().folder),indent=2))
