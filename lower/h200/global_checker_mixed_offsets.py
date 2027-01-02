"""Exact relative-action exceptions for two entries in one B block.

Uses full 60-site permutations. A bad offset has at least one target
outside both suffix balls. No coverage is claimed without actual entries.
"""
from argparse import ArgumentParser
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from model import identity, moves, play, require

FACES = (3, 4, 6, 7)
GEN = FACES + tuple(f+8 for f in FACES)
PAD = bytes(196)


def mul(p, q):
    return q.translate(p + PAD)


def inverse(p):
    q = bytearray(len(p))
    for i, j in enumerate(p):
        q[j] = i
    return bytes(q)


def group():
    # BFS on full site permutations, retaining shortest scrambles.
    perms, index = [identity], {identity: 0}
    parent, via = array('I', [0]), bytearray([255])
    dist = bytearray([0])
    for i, p in enumerate(perms):
        table = p + PAD
        for m in GEN:
            q = moves[m].translate(table)
            if q not in index:
                index[q] = len(perms)
                perms.append(q)
                parent.append(i)
                via.append(m)
                dist.append(dist[i]+1)
        require(len(perms) <= 933120, 'group exceeds expected order')
    require(len(perms) == 933120 and max(dist) == 11, 'group order or diameter')
    require([dist.count(d) for d in range(12)] ==
            [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32],
            'distance census')
    # The corner and edge projections must jointly identify the full action.
    corners, edges = {}, {}
    seen = bytearray(len(perms))
    for p in perms:
        c = corners.setdefault(p[:24], len(corners))
        e = edges.setdefault(p[24:36], len(edges))
        require(c < 11520 and e < 81, 'projection size')
        k = 81*c+e
        require(not seen[k], 'unseen centre kernel')
        seen[k] = 1
    require(len(corners)==11520 and len(edges)==81 and all(seen), 'projection census')
    return perms, index, parent, via, dist


def path(i, parent, via):
    moves = []
    while i:
        moves.append(via[i])
        i = parent[i]
    return ''.join(format(m,'x') for m in reversed(moves))


def offsets(r, s, perms, index, dist):
    # d is bad iff there are x,y with cost(x)>r, cost(y)>s,
    # and y=d*x. Equivalently d=y*inverse(x).
    xs = [(i,inverse(p)) for i,p in enumerate(perms) if dist[i]>r]
    ys = [p for i,p in enumerate(perms) if dist[i]>s]
    out = array('I', [0])*len(perms)
    for _, xinv in xs:
        for y in ys:
            d = index[mul(y,xinv)]
            out[d] += 1
    require(sum(out)==len(xs)*len(ys), 'pair mass')
    return out


def run():
    perms, index, parent, via, dist = group()
    reports = []
    for r,s in ((10,10),(9,10),(10,9),(9,9)):
        counts = offsets(r,s,perms,index,dist)
        # Direct translation checks all 10/10 offsets and samples larger tables.
        bad = [i for i,n in enumerate(counts) if n]
        misses = [p for i,p in enumerate(perms) if dist[i]>r]
        if (r,s)==(10,10):
            controls = set(bad) | set(range(0,len(perms),997)) | {0}
        else:
            controls = set(bad[::max(1,len(bad)//64)]) | set(
                range(0,len(perms),max(1,len(perms)//64))) | {0}
        for d in controls:
            actual = sum(dist[index[mul(perms[d],x)]]>s for x in misses)
            require(actual==counts[d], 'direct translation check')
        same = [i for i in bad if perms[i][24:36]==identity[24:36]]
        hist = Counter(counts[i] for i in bad)
        item = dict(left=r,right=s,misses_left=len(misses),
                    misses_right=sum(d>s for d in dist),
                    bad_offsets=len(bad),safe_offsets=len(perms)-len(bad),
                    same_edge_bad=len(same),shared_miss_histogram=dict(sorted(hist.items())),
                    direct_checks=len(controls))
        if (r,s)==(10,10):
            missed = [i for i,d in enumerate(dist) if d>10]
            ranks = {d:k for k,d in enumerate(bad)}
            paths = [path(i,parent,via) for i in missed]
            for i,w in zip(missed,paths):
                require(play(identity,[int(c,16) for c in w])==perms[i], 'miss replay')
            for i in bad:
                w=path(i,parent,via)
                require(play(identity,[int(c,16) for c in w])==perms[i], 'offset replay')
            item['offsets'] = [dict(id=i,scramble=path(i,parent,via),
                                    shared_misses=counts[i],
                                    edge_identity=i in same) for i in bad]
            item['miss_scrambles'] = paths
            item['product_indices'] = [
                ranks[index[mul(perms[y],inverse(perms[x]))]] for x in missed for y in missed
            ]
        reports.append(item)
    return dict(order=len(perms),projection=[11520,81],
                metric='shortest B-face scramble on full 60-site permutations',
                reports=reports)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    p.add_argument('--check',type=Path,help='require byte-identical saved report')
    a=p.parse_args()
    data=json.dumps(run(),indent=2,sort_keys=True)+'\n'
    if a.check:
        require(a.check.read_text()==data, 'saved report differs')
    if a.output:
        a.output.write_text(data)
    elif not a.check:
        print(data,end='')
