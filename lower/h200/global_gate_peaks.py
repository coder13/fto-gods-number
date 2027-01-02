"""Find a heuristic minimizer per farthest centre pair orbit. No depth exclusion."""
from fractions import Fraction
from collections import Counter
from itertools import product
from tempfile import TemporaryDirectory
import json
import subprocess

from conditional_min import HERE, GROUP, SITES, LABELS, brute, counts, weights, partition, best
from global_gate import PALETTES, palette_graph
from model import solved, parity, play, require, step, witness
from run import parse
from symmetric import realize


def peak_classes():
    index, dist, _, _ = palette_graph()
    peaks = [[x for x,k in ids.items() if dist[k]==7] for ids in index]
    require([len(v) for v in peaks]==[132,132], 'changed peak layer')
    rows = set()
    for pair in product(*peaks):
        y = bytearray(solved)
        for sites, colours in zip(PALETTES,pair):
            for j,c in zip(sites,colours):
                y[j] = c
        rows.add(bytes(y[36:]))
    require(len(rows)==132**2,'pair duplication')
    orbits = []
    while rows:
        x = solved[:36]+min(rows)
        orbit = {step(c,step(x,p[36:])) for p,c in GROUP}
        require(orbit<=rows and 576%len(orbit)==0,'peak orbit mismatch')
        rows -= orbit
        orbits.append(sorted(orbit))
    return orbits


def minimize(orbits, binary):
    # Independently vary the even edge assignment and the centre orientation
    # against each of 40 corner representatives. The score transport checks
    # in weights() are essential to the two separate orbit choices.
    brute(binary)
    winners = [None]*len(orbits)
    for r,m,den in weights(counts(binary,23),partition()):
        cost,_,edge = best(m,SITES[0],LABELS[0],True)
        require(not parity(edge),'odd edges')
        for i,orbit in enumerate(orbits):
            v,centres = min((sum(m[j,a] for j,a in enumerate(z,36)),z) for z in orbit)
            x = r+edge+centres
            score = Fraction(cost+v,den)
            require(score==Fraction(sum(m[j,x[j]] for j in range(24,60)),den),'score')
            if winners[i] is None or (score,x)<winners[i]:
                winners[i] = (score,x)
    return winners


def main():
    orbits = peak_classes()
    with TemporaryDirectory() as tmp:
        binary = tmp+'/weights'
        subprocess.run(['c++','-std=c++17','-O3',HERE/'conditional_min.cpp','-o',binary],check=True)
        winners = minimize(orbits,binary)
    cases = []
    for i,(score,x) in enumerate(winners):
        path = witness(parse(realize(x)),x[:24])
        require(play(solved,path)==x,'illegal peak')
        h = sum(step(c,step(x,p))==x for p,c in GROUP)
        cases.append(dict(pair_orbit=i, pairs=len(orbits[i]), state=x.hex(),
                          stabilizer=h, conditional=str(score)))
    print(json.dumps(dict(pairs=sum(map(len,orbits)), orbits=len(orbits),
                          orbit_sizes=dict(sorted(Counter(map(len,orbits)).items())),
                          cases=cases),indent=2))


if __name__=='__main__':
    main()
