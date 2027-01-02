"""Check the two-end count from the 60-site move tables and a native union report."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path

from model import moves,require,rotations,solved

ROOT = Path(__file__).resolve().parent / 'results'
TOTAL = 31408133379194880000000
CORNERS = 11520
HIST = [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]


def transitions(sites,faces):
    # Build actual site permutations, using no trit or corner indexing
    # from the native construction.
    requested = [moves[i] for a in faces for i in (a,a+8)]
    table = []
    keys = [bytes(sites)]
    ids = {keys[0]:0}
    for state in keys:
        row = []
        for m in requested:
            y = bytes(state[m[j]-sites.start] for j in sites)
            if y not in ids:
                ids[y] = len(keys)
                keys.append(y)
            row.append(ids[y])
        table.append(row)
    return table


def histogram(faces):
    corner = transitions(range(24),faces)
    edge = transitions(range(24,36),faces)
    require((len(corner),len(edge))==(CORNERS,81),'outer actions')
    seen = bytearray(81*CORNERS)
    seen[0]=1
    queue = [0]
    hist = [[0]*12 for _ in corner]
    for x in queue:
        c,a = divmod(x,81)
        d = seen[x]-1
        require(d<12,'outer depth')
        hist[c][d]+=1
        for t,e in zip(corner[c],edge[a]):
            y = t*81+e
            if not seen[y]:
                seen[y]=d+2
                queue.append(y)
    require(len(queue)==81*CORNERS and list(map(sum,zip(*hist)))==HIST,'outer distribution')
    return hist


def read(path):
    data = path.read_bytes()
    lines = data.decode().splitlines()
    hist = [list(map(int,x.split()[2:])) for x in lines if x.startswith('group ')]
    require(hist==[HIST,HIST],'native outer groups')
    require(any(x.startswith('direct distinct 163305 ') for x in lines),'physical control')
    require('B label classes 30800 first-factor classes 960' in lines,'relabel classes')
    rows = [list(map(int,x.split()[1:])) for x in lines if x.startswith('cell ')]
    require([x[0] for x in rows]==list(range(len(rows))) and 3<=len(rows)<=9,'depths')
    require(lines[-1].startswith('summary '),'incomplete output')
    groups,middles,visits,checked = map(int,lines[-1].split()[1:])
    require(sum(x[1] for x in rows)==middles and groups<=middles and visits>0 and checked>0,
            'native summary')
    return dict(sha256=sha256(data).hexdigest(),blocks=groups,expanded_middles=middles,
                lookups=visits,direct_checks=checked),rows


def recover(path,comparison=None):
    meta,rows=read(path)
    if comparison is not None:
        _,other=read(comparison)
        require(rows==other,'enumeration variants differ')
    left = histogram((0,1,2,5))
    right = histogram((3,4,6,7))
    cum = list(accumulate(map(sum,zip(*right))))
    tally=0
    cells=0
    proof=[]
    for d,n,k,low,high,added,total in rows:
        weights = Counter(sum(a*cum[min(11,23-d-i)] for i,a in enumerate(h)) for h in left)
        require(min(weights)==low and max(weights)==high and 0<=k<=n*CORNERS,'outer weights')
        # For any threshold T, k*T minus all deficits below T is a
        # lower bound on the sum of the k weights actually retained.
        # Maximize the bound by stopping at the first crossing of k.
        count = 0
        for t in sorted(weights):
            count+=n*weights[t]
            if count>=k:
                break
        deficit = sum((t-w)*a for w,a in weights.items() if w<t)
        price = k*t-n*deficit
        require(price>=0 and added==price,'dual price')
        tally+=price
        cells+=k
        require(total==tally<=TOTAL,'cumulative count')
        proof.append(dict(depth=d,middles=n,new_keys=k,cutoff=t,deficit_per_middle=deficit,
                          additional=price,positions=tally))
    return dict(native=meta,model_sha256=sha256(solved+b''.join(moves+rotations)).hexdigest(),
                budget=23,keys=cells,levels=proof,distinct_positions_at_least=tally,
                all_positions=TOTAL,coverage_percent_at_least=100*tally/TOTAL,
                outside_at_most=TOTAL-tally)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path,nargs='?',default=ROOT/'global-checker-eight.txt')
    p.add_argument('--compare',type=Path,help='require identical counts from another native run')
    a=p.parse_args()
    print(json.dumps(recover(a.path,a.compare),indent=2))
