"""Combine the three-turn merged sets with the single-route baseline.

The choice is per starting pattern and colour class. The same family
of corner rows might appear in the independent short-projection lift,
so cap the common population by named-body thresholds.
"""
from collections import Counter
from hashlib import sha256
import json
from global_frontier_adaptive import (CLASSES, PUZZLE, R, cap, chosen, envelope,
                                      flatten, frontier, profiles, require, size)

FILES = ['forks','merged','multi']


def paths(key):
    return R/f'global-frontier-{key}.tsv'


def counts(scores):
    forks = {}
    for line in paths('forks').read_text().splitlines():
        d,x,m,n,u,v = line.split()
        require(d=='3' and n=='2' and u!=v and len(u)<=3 and len(v)<=3 and
                x not in forks,'three-turn pair')
        forks[x] = int(m)
    require(len(forks)==4 and sum(forks.values())==168,'setup orbits')
    merged = set()
    by_pair = {}
    for line in paths('merged').read_text().splitlines():
        d,x,*v = line.split()
        require(d=='3' and x in forks and x not in by_pair and len(v)==48,'merged input')
        values = [int(z) for z in v]
        require(0<min(values) and max(values)<=2*max(scores),'bin count')
        merged.update(values)
        by_pair[x] = sum(values)
    require(set(by_pair)==set(forks) and not merged.intersection(scores),'ambiguous score')
    classes = Counter()
    ordinary = Counter()
    combined = 0
    n = 0
    seen = set()
    for line in paths('multi').read_text().splitlines():
        d,z,m = map(int,line.split())
        require(m>0 and (d,z) not in seen,'profile weight')
        seen.add((d,z))
        classes[d] += m
        if z in scores:
            h,t = scores[z]
            require(h==min(23-d,15),'ordinary budget')
            for k,a in t.items():
                ordinary[k] += a*m
        else:
            require(z in merged and d<=8,'unknown merge')
            combined += z*m
            n += m
    shells = dict(tuple(map(int,row.split())) for row in
                  (R/'global-frontier-centres.tsv').read_text().splitlines())
    require(classes=={d:48*m for d,m in shells.items()} and
            sum(classes.values())==CLASSES,'class totals')
    return by_pair,ordinary,combined,n


def report():
    scores = profiles()
    pairs,h,bonus,n = counts(scores)
    old = size(chosen(scores))
    # If a merged body has at least k corners then one of its two
    # routes supplies at least ceil(k/2). Count both possibilities.
    # 'envelope' was scaled by CLASSES. Undo it exactly.
    worst = envelope(scores)
    curve = [0]*11522
    for j in range(11520,0,-1):
        require(worst[j]%CLASSES==0,'normalization')
        curve[j] = curve[j+1]+worst[j]//CLASSES
    upper = h.copy()
    for k in range(1,11521):
        upper[k] += 2*n*(curve[(k+1)//2]-(curve[(k+2)//2] if k<11520 else 0))
    a = flatten(frontier())
    new = size(h)+bonus
    overlap = cap(a,upper)
    require(old<new and 0<=overlap<=size(a),'merge or overlap accounting')
    return dict(input_sha256={k:sha256(paths(k).read_bytes()).hexdigest() for k in FILES},
                bin_width=27,occupied_per_pattern=pairs,
                merged_classes=n,total_classes=CLASSES,ordinary_guarantee=size(h),
                merged_guarantee=bonus,combined_centre_floor=new,
                increase_over_single_route=new-old,frontier_positions=size(a),
                intersection_cap=overlap,union_at_least=new+size(a)-overlap,
                unclassified_at_most=PUZZLE-(new+size(a)-overlap))


if __name__=='__main__':
    print(json.dumps(report(),indent=2))
