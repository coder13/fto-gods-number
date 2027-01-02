"""Count legal centre-pair orbits over the complete canonical edge index.

Uses cycle constraints on the full paired action, including palette exchange.
This counts target bodies without generating centre-pair ranks.
"""
import argparse
from collections import Counter
from math import factorial, prod
from operator import itemgetter
import json
from pathlib import Path
from time import perf_counter

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_target_ownership import Canonical
from global_checker_target_schedule import load_edges
from global_checker_target_shards import N
from model import corner_tree, parity, require, solved


def fixed_centres(p,c):
    palettes=(tuple(AS),tuple(BS))
    choices={i:tuple(sorted({solved[j] for j in sites}))
             for sites in palettes for i in sites}
    slot={(k,col):4*k+t for k,sites in enumerate(palettes)
          for t,col in enumerate(sorted({solved[j] for j in sites}))}
    inv={c[i]:i for i in range(60)}
    left=set(range(36,60));cycles=[]
    while left:
        first=min(left);cycle=[];i=first
        while i not in cycle:
            require(i in left,'centre cycle')
            cycle.append(i);left.remove(i);i=p[i]
        require(i==first,'centre permutation')
        options=[]
        for col in choices[first]:
            cur=col;counts=[0]*8;valid=True
            for j in cycle:
                if cur not in choices[j]:
                    valid=False;break
                side=0 if j in palettes[0] else 1
                counts[slot[side,cur]]+=1
                cur=inv[cur]
            if valid and cur==col and max(counts)<=3:
                options.append(tuple(counts))
        cycles.append(options)
    mass={(0,)*8:1}
    for options in cycles:
        nxt=Counter()
        for a,n in mass.items():
            for b in options:
                v=tuple(x+y for x,y in zip(a,b))
                if max(v)<=3:nxt[v]+=n
        mass=nxt
    return mass.get((3,)*8,0)


def cycles(perm):
    left=set(range(len(perm)));out=[]
    while left:
        i=min(left);row=[]
        while i in left:
            left.remove(i);row.append(i);i=perm[i]
        require(i==row[0],'permutation cycle')
        out.append(row)
    return out


def fixed_edges(p,c):
    """Count even bijections x satisfying x_i = c(x_{p(i)})."""
    return fixed_even([i-24 for i in p[24:36]],[i-24 for i in c[24:36]])


def fixed_even(p,c):
    """Count even permutations x intertwining p and inverse(c)."""
    a=cycles(p)
    ci=[c.index(i) for i in range(len(c))]
    b=cycles(ci)
    if Counter(map(len,a))!=Counter(map(len,b)):return 0
    multiplicities=Counter(map(len,a))
    total=prod((k**n)*factorial(n) for k,n in multiplicities.items())
    # The centralizer contains an odd permutation iff a cycle has even
    # length or two cycles have the same odd length.
    odd=any(k%2==0 or n>=2 for k,n in multiplicities.items())
    if odd:
        require(total%2==0,'edge parity split')
        return total//2
    mapping=[None]*len(p)
    for length in multiplicities:
        aa=[v for v in a if len(v)==length]
        bb=[v for v in b if len(v)==length]
        for u,v in zip(aa,bb):
            for i,j in zip(u,v):mapping[i]=j
    require(sorted(mapping)==list(range(len(p))),'edge intertwiner')
    return total if parity(mapping)==0 else 0


def fixed_corners(group):
    corners=sorted(corner_tree());domain=set(corners)
    counts=[]
    for p,c in group:
        get=itemgetter(*p[:24]);table=c+bytes(196)
        n=0
        for x in corners:
            y=bytes(get(x)).translate(table)
            require(y in domain,'corner action')
            n+=y==x
        counts.append(n)
    return counts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edges',type=Path);p.add_argument('--output',type=Path)
    a=p.parse_args();start=perf_counter()
    edges=load_edges(a.edges);can=Canonical()
    fixed=[fixed_centres(p,c) for p,c in can.group]
    require(fixed[0]==N*N,'identity fixed count')
    hist=Counter();by_h=Counter();total=0;mass=0
    for edge,h in edges:
        by_h[h]+=1
        if h==1:
            count=N*N
        else:
            s=solved[:24]+edge+solved[36:]
            stab=[i for i,(get,c) in enumerate(can.edge) if bytes(get(s)).translate(c)==edge]
            require(len(stab)==h,'edge stabilizer')
            v=sum(fixed[i] for i in stab)
            require(v%h==0,'Burnside integral')
            count=v//h
        hist[h,count]+=1;total+=count
        mass+=N*N*(576//h)
    require(mass==239500800*N*N,'body mass')
    edge_fixed=[fixed_edges(p,c) for p,c in can.group]
    corner_fixed=fixed_corners(can.group)
    require(edge_fixed[0]==239500800 and corner_fixed[0]==11520,'identity fixed')
    full_sum=sum(e*k*f for e,k,f in zip(edge_fixed,corner_fixed,fixed))
    require(full_sum%576==0,'full Burnside integral')
    full_orbits=full_sum//576
    report=dict(edge_classes=len(edges),edge_stabilizers=dict(sorted(by_h.items())),
                centre_orbits_by_edge_stabilizer=[dict(stabilizer=h,orbits=n,edges=v)
                    for (h,n),v in sorted(hist.items())],
                body_orbits=total,raw_bodies=mass,full_state_orbits=full_orbits,
                raw_states=mass*11520,seconds=perf_counter()-start,
                scope='Computational Burnside count on legal product domain; not a coverage proof.')
    text=json.dumps(report,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text,end='')


if __name__=='__main__':main()
