"""Admissible face-cost partition bounds for regular FTO.

The edge projection tracks k named edges; the corner projection tracks
all corner stickers. Distances start at all free solved frames. Two
complementary face costs sum to one on every turn.
"""
from array import array
from collections import Counter, deque
from itertools import permutations
import argparse
import json
from pathlib import Path

from model import frames, moves, solved, step


def graph(states, advance):
    ids = {s:i for i,s in enumerate(states)}
    arcs = array("I")
    for s in states:
        for move in moves:
            t = advance(s,move)
            if t not in ids:
                raise ValueError("projection not closed")
            arcs.append(ids[t])
    return ids, arcs


def corner_graph():
    # Discover all corner projections reachable from any allowed frame.
    states = list(dict.fromkeys(f[:24] for f in frames))
    seen = set(states)
    for s in states:
        for p in moves:
            t = bytes(s[i] for i in p[:24])
            if t not in seen:
                seen.add(t)
                states.append(t)
    ids, arcs = graph(states,lambda s,p:bytes(s[i] for i in p[:24]))
    return ids, arcs, [ids[f[:24]] for f in frames]


def edge_graph(k):
    if not 1 <= k <= 6:
        raise ValueError("pilot supports 1..6 edges")
    labels = solved[24:24+k]
    inv = []
    for p in moves:
        inv.append(tuple(p[24:36].index(24+i) for i in range(12)))
    by_move = dict(zip(moves, inv))
    states = list(permutations(range(12),k))
    ids, arcs = graph(states,lambda s,p:tuple(by_move[p][i] for i in s))
    def project(s):
        return tuple(s[24:36].index(c) for c in labels)
    return ids, arcs, [ids[project(f)] for f in frames], project


def distances(arcs, goals, costs):
    n = len(arcs)//16
    d = bytearray([255])*n
    q = deque()
    for g in goals:
        if d[g]:
            d[g] = 0
            q.append(g)
    while q:
        u = q.popleft()
        du = d[u]
        for j,c in enumerate(costs):
            v = arcs[16*u+j]
            dv = du+c
            if dv < d[v]:
                d[v] = dv
                if c:
                    q.append(v)
                else:
                    q.appendleft(v)
    if 255 in d:
        raise ValueError("unreachable projection")
    # Local potential inequalities certify admissibility independently
    # of the 0-1 BFS order. Costs are symmetric under move inversion.
    for g in goals:
        if d[g]:
            raise AssertionError("goal distance")
    for u,du in enumerate(d):
        for j,c in enumerate(costs):
            if du > c+d[arcs[16*u+j]]:
                raise AssertionError("potential inequality")
    return d


def unweighted_ceiling(arcs, goals):
    """Check a descending path to a goal at every projected vertex."""
    d = distances(arcs,goals,[1]*16)
    goal_set = set(goals)
    for u,du in enumerate(d):
        if du == 0:
            if u not in goal_set:
                raise AssertionError("zero outside goals")
        elif not any(d[arcs[16*u+j]] == du-1 for j in range(16)):
            raise AssertionError("missing descent")
    return max(d)


def run(k, mask, states):
    if not 0 < mask < 255:
        raise ValueError("nontrivial face mask required")
    ci,ca,cg = corner_graph()
    ei,ea,eg,ep = edge_graph(k)
    # Edge pays for faces in mask; corners pay for the complement.
    ec = [int(bool(mask & (1 << (m%8)))) for m in range(16)]
    cc = [1-c for c in ec]
    ed = distances(ea,eg,ec)
    cd = distances(ca,cg,cc)
    results = []
    for name,s in states:
        e,c = ed[ei[ep(s)]],cd[ci[s[:24]]]
        results.append(dict(id=name,edge=e,corner=c,bound=e+c))
    return dict(k=k,edge_face_mask=mask,edge_states=len(ei),corner_states=len(ci),
                edge_distances=dict(sorted(Counter(ed).items())),
                corner_distances=dict(sorted(Counter(cd).items())),
                results=results)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("targets",type=Path,help="TSV: id, 60-byte state hex")
    p.add_argument("--edges",type=int,default=5)
    p.add_argument("--mask",type=lambda v:int(v,0),default=sum(1<<i for i in (0,1,2,5)))
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    states=[]
    for line in a.targets.read_text().splitlines():
        name,raw,*_=line.split("\t")
        s=bytes.fromhex(raw)
        if len(s)!=60:
            raise ValueError("state size")
        states.append((name,s))
    out=json.dumps(run(a.edges,a.mask,states),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
