"""Bound the power of complementary checkerboard cost partitions."""
from collections import Counter
from itertools import combinations
import argparse
import json
from pathlib import Path
from global_checker_cost_pdb import corner_graph, edge_graph, distances, unweighted_ceiling
from model import group_actions, moves, step


def face_orbits(k):
    perms = set()
    for p,_ in group_actions():
        inv = bytes(p.index(i) for i in range(60))
        perms.add(tuple(moves.index(step(inv,step(m,p)))%8 for m in moves[:8]))
    remaining = set(combinations(range(8),k))
    out = []
    while remaining:
        x = min(remaining)
        orbit = {tuple(sorted(p[i] for i in x)) for p in perms}
        if not orbit <= remaining:
            raise AssertionError("face orbit overlap")
        remaining -= orbit
        out.append((x,len(orbit)))
    return out


def run(k):
    ci,ca,cg = corner_graph()
    ei,ea,eg,_ = edge_graph(k)
    unweighted = dict(edge_max=unweighted_ceiling(ea,eg),
                      corner_max=unweighted_ceiling(ca,cg))
    rows = []
    for faces,multiplicity in face_orbits(4):
        for f in (faces,tuple(i for i in range(8) if i not in faces)):
            ec = [int(m%8 in f) for m in range(16)]
            ed = distances(ea,eg,ec)
            cd = distances(ca,cg,[1-c for c in ec])
            rows.append(dict(edge_paid_faces=list(f), representative_orbit=multiplicity,
                             edge_max=max(ed),corner_max=max(cd),
                             sum_max_ceiling=max(ed)+max(cd),
                             edge_histogram=dict(sorted(Counter(ed).items())),
                             corner_histogram=dict(sorted(Counter(cd).items()))))
    return dict(tracked_edges=k,edge_states=len(ei),corner_states=len(ci),
                unweighted_ceiling=unweighted,
                scope="Representatives of 4/4 face partitions and complements, fixed named edge pattern; ceilings are for these abstractions only.",
                rows=rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--edges",type=int,default=6)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out=json.dumps(run(a.edges),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
