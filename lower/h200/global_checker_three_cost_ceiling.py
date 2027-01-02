"""Screen all disjoint binary face allocations to three projections."""
from collections import Counter, deque
from math import factorial,prod
import argparse
import json
from pathlib import Path

from family_wave_mixed_kernel import chain
from global_checker_cost_pdb import corner_graph
from model import identity,moves


def edge_free_orders():
    orders=[]
    for mask in range(256):
        generators=[bytes(moves[f][24+i]-24 for i in range(12))+identity[12:]
                    for f in range(8) if mask>>f&1]
        tables,_,_,_=chain(generators)
        order=prod(map(len,tables))
        if (factorial(12)//2)%order:raise AssertionError("edge subgroup order")
        orders.append(order)
    return orders


def corner_cost_maxima():
    ids,arcs,goals=corner_graph()
    n=len(ids)
    out=[]
    for paid in range(256):
        d=bytearray([255])*n
        q=deque()
        for g in goals:
            if d[g]:d[g]=0;q.append(g)
        while q:
            u=q.popleft();du=d[u]
            for m in range(16):
                v=arcs[16*u+m]
                cost=(paid>>(m%8))&1
                if du+cost<d[v]:
                    d[v]=du+cost
                    if cost:q.append(v)
                    else:q.appendleft(v)
        if 255 in d:raise AssertionError("corner reachability")
        for u,du in enumerate(d):
            if any(du>((paid>>(m%8))&1)+d[arcs[16*u+m]] for m in range(16)):
                raise AssertionError("corner potential")
        out.append(max(d))
    return out


def run():
    edges=edge_free_orders()
    corners=corner_cost_maxima()
    if edges[0]!=1 or edges[255]!=factorial(12)//2 or corners[255]!=6:
        raise AssertionError("projection controls")
    # The edge projection can always finish in 11 turns. If the free
    # subgroup is A12, it can finish at zero cost from every legal edge.
    # The joint named centres can finish in 10 unweighted turns.
    # No paid faces implies zero cost, even without a subgroup test.
    hist=Counter()
    example={}
    for ep in range(256):
        for cp in range(256):
            if ep&cp:continue
            zp=255^(ep|cp)
            eb=0 if edges[255^ep]==factorial(12)//2 else 11
            cb=corners[cp]
            zb=12 if zp else 0
            if eb and cb and zb:
                raise AssertionError("allocation lacks a zero-cost projection")
            bound=eb+cb+zb
            hist[bound]+=1
            example.setdefault(bound,[ep,cp,zp])
    if sum(hist.values())!=3**8:raise AssertionError("allocation count")
    return dict(allocations=3**8,maximum_ceiling=max(hist),
                ceiling_histogram=dict(sorted(hist.items())),
                example_at_max=example[max(hist)],
                edge_free_subgroup_orders=edges,corner_paid_maxima=corners,
                scope="Disjoint binary face costs: full edges, all corners, joint named centres. "
                      "Each projection independently chooses a goal frame. Centre maximum 12 and "
                      "edge maximum 11 use the separately audited BFS censuses.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out=json.dumps(run(),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    r=json.loads(out)
    print(json.dumps({k:v for k,v in r.items() if k not in
                      ("edge_free_subgroup_orders","corner_paid_maxima")},indent=2))
