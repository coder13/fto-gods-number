"""Exact four-block MDD order census on the globally reachable shallow ball."""
from itertools import permutations
from time import perf_counter
import json

from global_checker_factor_mdd import BLOCKS
from model import frames, moves, step


def size(rows,order):
    # Build the reduced trie bottom-up. Each distinct suffix relation is
    # interned once at each level. IDs at the next level are local to it.
    words=[tuple(row[i] for i in order) for row in rows]
    children={w:1 for w in words}
    nodes=arcs=0
    for level in range(3,-1,-1):
        groups={}
        for prefix,child in children.items():
            groups.setdefault(prefix[:level],[]).append((prefix[level],child))
        unique={}
        parent={}
        for prefix,edges in groups.items():
            key=tuple(sorted(edges))
            if key not in unique:
                unique[key]=len(unique)+1
                nodes+=1
                arcs+=len(key)
            parent[prefix]=unique[key]
        children=parent
    assert len(children)==1
    return nodes,arcs


def run():
    start=perf_counter()
    ball=set(frames)
    layers=[len(ball)]
    for _ in range(3):
        ball |= {step(s,m) for s in ball for m in moves}
        layers.append(len(ball))
    rows={tuple(bytes(s[i] for i in block) for block in BLOCKS) for s in ball}
    assert len(rows)==len(ball)
    orders=[]
    for order in permutations(range(4)):
        nodes,arcs=size(rows,order)
        orders.append(dict(order=order,nodes=nodes,arcs=arcs))
    orders.sort(key=lambda r:(r['arcs'],r['nodes'],r['order']))
    return dict(scope='Exact depth-3 global visible ball, four-block reduced tries only.',
                layer_sizes=layers,blocks=['corners','edges','center A','center B'],
                orders=orders,seconds=round(perf_counter()-start,3))


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
