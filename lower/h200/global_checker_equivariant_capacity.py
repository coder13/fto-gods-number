"""Bound a symmetry-equivariant choice of shortest outer edge paths."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from global_checker_inverse_capacity import fixed_even_edges, parity
from global_checker_outer_extension import rank10
from extend23 import rename
from model import group_actions, identity, moves, play, require, solved, step

HERE=Path(__file__).resolve().parent


def cycles(p):
    seen=set();out=[]
    for i in range(len(p)):
        if i in seen:continue
        row=[];j=i
        while j not in seen:
            seen.add(j);row.append(j);j=p[j]
        require(j==i,"cycle");out.append(row)
    return out


def fixed(p,c):
    """Enumerate even x satisfying x[i] = c[x[p[i]]]."""
    ci=[c.index(i) for i in range(12)]
    a,b=cycles(p),cycles(ci)
    if sorted(map(len,a))!=sorted(map(len,b)):return
    x=[0]*12
    def visit(i,used):
        if i==len(a):
            if not parity(x):yield bytes(x)
            return
        u=a[i]
        for j,v in enumerate(b):
            if used>>j&1 or len(u)!=len(v):continue
            for off in range(len(v)):
                for k,t in enumerate(u):x[t]=v[(off+k)%len(v)]
                yield from visit(i+1,used|1<<j)
    yield from visit(0,0)


def edge_action(x,p,c):
    return bytes(c[x[p[i]]] for i in range(12))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--edge-cache",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    require(not a.output.exists(),"fresh output")
    H=[(p,c) for p,c in group_actions() if step(c,step(solved,p))==solved]
    require(len(H)==48,"goal stabilizer")
    hs=set(H)
    require(all((step(p,q),step(d,c)) in hs
                for p,c in H for q,d in H),"subgroup closure")
    for p,c in H:
        turn=rename(p,range(16))
        require(all(step(moves[m],p)==step(p,moves[turn[m]]) for m in range(16)),
                "labelled move conjugation")
        require(all(step(c,step(step(solved,moves[m]),p))==
                    step(step(c,step(solved,p)),moves[turn[m]]) for m in range(16)),
                "move transport")
    bank=json.loads(gzip.decompress(
        (HERE/"results/nested-factors-v1/banks-ab.json.gz").read_bytes()))["corner"]
    K={play(solved,[int(c,16) for c in row["scramble"]]):len(row["scramble"])
       for row in bank}
    require(len(K)==225,"K")
    for p,c in H:
        for s,d in K.items():
            require(K.get(step(c,step(s,p)),999)<=d,"K cost closure")
    actions=[(bytes(i-24 for i in p[24:36]),bytes(i-24 for i in c[24:36]))
             for p,c in H]
    require(len(set(actions))==48,"edge action faithfulness")
    nonfree=set()
    for p,c in actions:
        if p==bytes(range(12)) and c==bytes(range(12)):continue
        rows=set(fixed(p,c))
        require(len(rows)==fixed_even_edges(p,c),"fixed-edge count")
        if p!=bytes(range(12)) or c!=bytes(range(12)):nonfree.update(rows)
    require(len(nonfree)<=162432,"nonfree union")
    # Every member is fixed by a nonidentity element. Count its orbit once.
    pending=set(nonfree); nf=[];hist=Counter()
    for x in sorted(nonfree):
        if x not in pending:continue
        orbit={edge_action(x,p,c) for p,c in actions}
        require(orbit<=nonfree and 48%len(orbit)==0,"orbit")
        pending.difference_update(orbit)
        nf.append((x,len(orbit)))
    fixed_sum=sum(fixed_even_edges(p,c) for p,c in actions)
    require((239500800-len(nonfree))%48==0 and
            fixed_sum==48*((239500800-len(nonfree))//48+len(nf)),
            "Burnside edge reconciliation")
    edge=json.loads((HERE/"results/nested-factors-v1/edge-hist.json").read_text())["histogram"]
    import mmap
    with a.edge_cache.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as dist:
        require(len(dist)==239500800,"edge cache")
        for x,size in nf:
            def distance(y):
                return dist[rank10([y.index(i) for i in range(12)])]
            d=distance(x)
            require(all(distance(edge_action(x,p,c))==d for p,c in actions),"distance orbit")
            hist[d,size]+=1
    # Free edge orbits have one outer path. Nonfree ones have at most
    # |stabilizer| paths after saturation under H.
    weight=[0]*len(edge)
    for d,n in enumerate(edge):
        nonfree_mass=sum(size*count for (dd,size),count in hist.items() if dd==d)
        require((n-nonfree_mass)%48==0,"free orbit mass")
        weight[d]=(n-nonfree_mass)//48+sum((48//size)*count
                    for (dd,size),count in hist.items() if dd==d)
    middle=json.loads((HERE/"results/edge-capacity-v1/depth16.json").read_text())["pair_cost_hist"]
    centers=json.loads((HERE/"results/nested-factors-v1/center-conjugates.json").read_text())["hist"]
    corner=[(0,1),(9,16),(18,208)]
    def cap(b,eh,mh):
        return sum(ne*nv*nk for e,ne in enumerate(eh) for v,nv in enumerate(mh)
                   for k,nk in corner if e+v+k<=b)
    rows=[]
    for s in range(7):
        main=sum(16**j*cap(23-j,weight,middle) for j in range(s+1))
        extra=48*sum(16**j*cap(23-j,edge,centers) for j in range(s+1))
        rows.append(dict(max_trailing_moves=s,orbit_upper=main+extra,
                         main=main,extra=extra))
    result=dict(goal_stabilizer=48,nonfree_edges=len(nonfree),nonfree_edge_orbits=len(nf),
                nonfree_hist=[dict(distance=d,orbit_size=size,count=n)
                              for (d,size),n in sorted(hist.items())],
                source_weight_by_distance=weight,rows=rows,
                full_symmetry_classes=654336112126691174304,
                scope="Choose one shortest outer edge path per free H-orbit, transport "
                      "under the solved-fixing subgroup H of order 48, and saturate "
                      "nonfree choices under their stabilizers. Count all <=16 edge "
                      "fixing middles, 225 corner paths, and arbitrary trailing moves. "
                      "The separate center-bank term is multiplied by 48 to allow all "
                      "H-transports of one outer path per raw edge, without quotienting. "
                      "Conditional on native census inputs; no unrestricted bound.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="nonfree_hist"},indent=2))


if __name__=="__main__":
    main()
