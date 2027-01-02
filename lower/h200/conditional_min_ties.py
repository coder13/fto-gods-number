"""Independently enumerate all ties at the winning corner from conditional_min.json."""
from functools import cache
from itertools import product
from conditional_min import (HERE, GROUP, SITES, LABELS, ROWS, INDEX, weights, counts,
                             require, parity, step, play, solved, realize, parse, witness,
                             images, Fraction, tables, numerator, ways)
from coverage_probe import selected_bodies
import json
import gzip
import tarfile
from model import moves, frames
from tempfile import TemporaryDirectory
import subprocess


def optimal(m,sites,labels,edge):
    # Assign right-to-left, counting larger labels still to the left.
    @cache
    def suffix(left,odd):
        n=sum(left)
        if not n:
            return (None,[]) if odd else (0,[b''])
        best=None
        rows=[]
        for j,a in enumerate(labels):
            if not left[j]:continue
            rem=list(left)
            rem[j]-=1
            flip=sum(rem[j+1:])%2 if edge else 0
            cost,paths=suffix(tuple(rem),odd^flip)
            if cost is None:continue
            cost+=m[sites[n-1],a]
            if best is None or cost<best:
                best=cost
                rows=[]
            if cost==best:
                rows.extend(path+bytes([a]) for path in paths)
        return best,rows
    return suffix((1 if edge else 3,)*len(labels),0)


def ties(binary,depth,reported):
    r=ROWS[reported['corner_index']]
    _,m,den=next(weights(counts(binary,depth),[r]))
    chunks=[optimal(m,sites,labels,k==0) for k,(sites,labels) in enumerate(zip(SITES,LABELS))]
    require(Fraction(sum(c for c,_ in chunks),den)==Fraction(reported['exact']),'cost')
    states=set()
    for rows in product(*(rows for _,rows in chunks)):
        x=bytearray(r+solved[24:])
        for sites,row in zip(SITES,rows):
            for i,a in zip(sites,row):x[i]=a
        require(not parity(x[24:36]),'edge parity')
        states.add(bytes(x))
    require(len(states)==reported['ties_for_corner'] and
            bytes.fromhex(reported['state']) in states,'ties')
    return states


def known_cases():
    with tarfile.open(HERE/'results/pilot24/ledger-handoff.tar.gz') as tf:
        files={1243:tf.extractfile('ledger/1243.txt.gz').read(),
               1160:(HERE/'results/runpod-a40/target-ledgers/1160.txt.gz').read_bytes()}
    return {i:gzip.decompress(blob).decode().splitlines() for i,blob in files.items()}


def control(x,ledgers):
    for i,lines in ledgers.items():
        body=bytes.fromhex(lines[0].split()[1])
        for p,c in GROUP:
            y=step(c,step(x,p))
            if y[24:]!=body:continue
            j=INDEX[y[:24]]
            w=parse(lines[1+j])
            require(play(y,w) in frames and len(w)<=23,'archive solution')
            # Pull moves on the image back to the representative.
            inv=bytes(p.index(a) for a in range(60))
            turns=[moves.index(step(p,step(moves[m],inv))) for m in w]
            require(play(x,turns) in frames,'transported solution')
            return dict(family=i,corner_index=j,solution=''.join(format(m,'x') for m in turns))
    return None


def run(binary):
    results=json.loads((HERE/'conditional_min.json').read_text())
    states=[ties(binary,d,results[str(d)]['minima'][0]) for d in (22,23)]
    require(states[0]==states[1],'different winners')
    remaining=states[0].copy()
    _,selected=selected_bodies()
    t=tables(23)
    ledgers=known_cases()
    reps=[]
    while remaining:
        x=min(remaining)
        orbit={step(c,step(x,p)) for p,c in GROUP}
        sub=orbit&states[0]
        require(sub<=remaining,'duplicate orbit')
        remaining-=sub
        b=x[24:]
        bodies=images(b)
        w=witness(parse(realize(x)),x[:24])
        require(play(solved,w)==x,'scramble replay')
        reps.append(dict(state=x.hex(),ties_in_orbit=len(sub),body_stabilizer=576//len(bodies),
                         state_stabilizer=576//len(orbit),selected=bool(bodies&selected),
                         control=control(x,ledgers),pair23=numerator(b,t)/ways(-1,23),scramble=''.join(format(a,'x') for a in w)))
    return sorted(reps,key=lambda r:r['pair23'])


if __name__=='__main__':
    with TemporaryDirectory(dir=HERE,prefix='conditional_min_') as tmp:
        exe=HERE/tmp/'conditional_min'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'conditional_min.cpp'),'-o',str(exe)],
                       check=True)
        print(json.dumps(run(exe),indent=2))
