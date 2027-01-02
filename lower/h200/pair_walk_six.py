"""Offline order-six survey. Scores are prioritization signals only."""
from collections import Counter
import csv
import gzip
from itertools import product
from pathlib import Path
from statistics import correlation,mean
from axis import rows
from fixed_rows import fixed
from lifts import lifts,subgroups
from model import group_actions,identity,parity,play,solved,step,require
from pair_walk_order import score
from run import parse
from symmetric import orbit,realize
from target_ledger import catalogue_bases


def generate():
    parts = [orbit(i) for i in (36,45)]
    seen = set()
    orbits = set()
    for group in subgroups(6):
        for h in lifts(group):
            if frozenset(h) in orbits:
                continue
            edges = [bytes(e[i] for i in range(24,36)) for e in rows(h,range(24,36))
                     if not parity([e[i] for i in range(24,36)])]
            if not edges:
                continue
            for p,c in group_actions():
                q = bytes(p.index(i) for i in identity)
                d = bytes(c.index(i) for i in identity)
                orbits.add(frozenset((step(q,step(r,p)),step(c,step(t,d))) for r,t in h))
            centres = [bytes(a[i] for i in range(36,60)) for a in rows(h,range(36,60))
                       if all(sorted(a[i] for i in part)==sorted(solved[i] for i in part)
                              for part in parts)]
            corners = frozenset.intersection(*(fixed(x) for x in h))
            for x,y in product(edges,centres):
                b = x+y
                if b in seen:
                    continue
                variants = {step(c,step(solved[:24]+b,p))[24:] for p,c in group_actions()}
                seen.update(variants)
                if len(variants)==96:
                    yield b,corners


def main():
    root = Path(__file__).parent/'results/pilot24'
    with gzip.open(root/'catalogue.gz','rt') as f:
        groups = {i:int(s.split()[1]) for i,s in enumerate(f,31)}
    with (root/'queue.tsv').open() as f:
        samples = {int(r['family']):int(r['covered22']) for r in csv.DictReader(f,delimiter='\t')
                   if r['shards22']=='24' and groups[int(r['family'])]==8}
    bases = catalogue_bases()
    pilot = sorted((score(play(solved,parse(bases[i])),-1,22),n,i) for i,n in samples.items())
    print('pilot',len(pilot),'correlation',correlation(*list(zip(*pilot))[:2]),
          'bottom/top 120',*[mean(n for x,n,i in block) for block in (pilot[:120],pilot[-120:])],
          'minimum',pilot[0])
    candidates = sorted((score(solved[:24]+b,-1,22),b,C) for b,C in generate())
    print('order-six',len(candidates),'fixed corners',Counter(len(C) for _,_,C in candidates))
    for s,b,C in candidates[:5]:
        base = realize(solved[:24]+b)
        require(play(solved,parse(base))[24:]==b,'failed to reconstruct body')
        print('candidate',s,b.hex(),len(C))


if __name__=='__main__':
    main()
