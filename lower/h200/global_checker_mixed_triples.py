"""Find three-entry covers missed by the pairwise 10/10 test."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

from global_checker_mixed_offsets import mul, inverse
from model import identity, play, require

HERE=Path(__file__).resolve().parent
REPORT=HERE/'results/global-checker-mixed-offsets.json'
OUTPUT=HERE/'results/global-checker-mixed-triples.json'


def run():
    r, = [r for r in json.loads(REPORT.read_text())['reports']
          if (r['left'],r['right'])==(10,10)]
    def replay(w):
        return play(identity,[int(c,16) for c in w])
    misses=[replay(w) for w in r['miss_scrambles']]
    bad=[replay(d['scramble']) for d in r['offsets']]
    require(len(set(misses))==32 and len(set(bad))==145 and bad[0]==identity,
            'physical identities')
    rank={p:i for i,p in enumerate(bad)}
    masks=[0]*len(bad)
    for n,k in enumerate(r['product_indices']):
        x,y=divmod(n,32)
        require(mul(misses[y],inverse(misses[x]))==bad[k], 'product orientation')
        masks[k] |= 1<<x
    # Independently translate the miss list for every recorded shift.
    missset=set(misses)
    for d,mask in zip(bad,masks):
        direct=sum(1<<i for i,x in enumerate(misses) if mul(d,x) in missset)
        require(direct==mask, 'translation mask')
    triples=[]
    edges=Counter()
    for i in range(1,len(bad)):
        for j in range(i+1,len(bad)):
            if masks[i]&masks[j]:
                continue
            k=rank.get(mul(bad[j],inverse(bad[i])))
            if k is None:
                continue
            # All pairs fail, yet the three placements cover the block.
            require(not any(mul(bad[i],x) in missset and
                            mul(bad[j],x) in missset for x in misses), 'joint gap')
            triples.append((i,j,k))
            e={p[24:36] for p in (identity,bad[i],bad[j])}
            edges[len(e)]+=1
    trace=''.join(f'{i} {j} {k}\n' for i,j,k in triples).encode()
    return dict(scope='anchored triples of distinct pairwise-forbidden 10/10 shifts',
                source_sha256=sha256(REPORT.read_bytes()).hexdigest(),
                triples=len(triples),distinct_edge_counts=dict(sorted(edges.items())),
                triples_sha256=sha256(trace).hexdigest(),examples=triples[:20])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    data=json.dumps(run(),indent=2,sort_keys=True)+'\n'
    if a.check:
        require(OUTPUT.read_text()==data,'saved triple report')
    else:
        print(data,end='')
