"""Bounded overlap audit against the latest completed family index."""
from distinct import ROOT, corner_tree, gzip, simplify_neighbor
from two_turn import candidates
from neighbor_seeds import canonical, ACTIONS, TAIL
from operator import itemgetter
from hashlib import sha256
from collections import Counter
from model import play, identity, moves, step

def main():
    corners=sorted(corner_tree())
    from itertools import product
    pair={(a,b):itemgetter(*play(identity,(b^8,a^8))) for a,b in product(range(16),repeat=2)}
    baseline=set()
    proposed=set()
    for path in sorted((ROOT/'lower/h200/results/neighbors-20261231').glob('*.txt.gz')):
        with gzip.open(path,'rt') as f:
            _,body=f.readline().split()
            body=bytes.fromhex(body)
            words=f.read().splitlines()
        for c,line in zip(corners,words,strict=True):
            w=tuple(int(x,16) for x in line)
            if len(w)!=23: continue
            state=c+body
            for b in range(16):
                v=simplify_neighbor(b,w,True)
                if v is None: continue
                for a in range(16):
                    if simplify_neighbor(a,v,True) is not None:
                        baseline.add(bytes(pair[a,b](state)))
            for a,b,_ in candidates(w[:3],len(w)):
                proposed.add(bytes(pair[a,b](state)))
    novel=proposed-baseline
    assert len(novel)==347396
    index=ROOT/'lower/h200/results/global-return-completed.tsv'
    complete={bytes.fromhex(line.split()[0]) for line in index.open()}
    sample=sorted(novel)
    totals=Counter()
    family_hits=Counter()
    corners_by_body={}
    for s in sample:
        body,g=canonical(s[24:])
        p,c=ACTIONS[g]
        mapped=bytes(c[s[j]] for j in p)
        assert mapped[24:]==body
        corners_by_body.setdefault(body,set()).add(mapped[:24])
        totals['completed_body' if body in complete else 'outside_completed_bodies']+=1
        family_hits[body]+=1
    print('index',len(complete),'sample',len(sample),'distinct bodies',len(family_hits))
    print('overlap',sorted(totals.items()))
    print('maximum sampled rows per family',max(family_hits.values()))
    # Compare individual full-state receipts, transporting to the same
    # canonical body and then minimizing under its stabilizer.
    from model import frames
    from functools import lru_cache
    @lru_cache(None)
    def stabilizer(body):
        return [(p,c) for p,c in ACTIONS
                if bytes(c[body[j-24]] for j in p[24:])==body]
    def key(x):
        body,g=canonical(x[24:])
        p,c=ACTIONS[g]
        corner=bytes(c[x[j]] for j in p[:24])
        return body,min(bytes(c[corner[j]] for j in p[:24])
                        for p,c in stabilizer(body))
    proposed={(body,min(bytes(c[x[j]] for j in p[:24])
                         for p,c in stabilizer(body)))
              for body,rows in corners_by_body.items() for x in rows}
    receipts=set()
    n=0
    with gzip.open(ROOT/'lower/h200/results/global-frontier-returns.tsv.gz','rt') as f:
        for line in f:
            raw,word=line.split()
            x=bytes.fromhex(raw)
            w=[] if word=='-' else [int(t,16) for t in word]
            assert len(x)==60 and len(w)<=23
            assert play(x,w) in frames
            receipts.add(key(x))
            n+=1
    # Additional individual certificates use native hexadecimal words.
    from run import parse
    for name in ('global-gaps-answers.tsv','global-gaps-derived.tsv',
                 'global-return-nine.tsv','global-return-extra.tsv'):
        count=0
        with (ROOT/'lower/h200/results'/name).open() as f:
            for line in f:
                raw,word=line.split()
                x=bytes.fromhex(raw)
                w=parse(word)
                assert len(x)==60 and len(w)<=23 and play(x,w) in frames
                receipts.add(key(x))
                count+=1
        print(name,'verified',count)
    print('splice orbits',len(proposed),'verified frontier receipt rows',n,
          'combined receipt orbits',len(receipts))
    print('overlap',len(proposed & receipts),
          'outside completed and frontier receipts',
          sum(b not in complete and (b,c) not in receipts for b,c in proposed))
    print('Scope: completed bodies, frontier returns and four individual receipt files.')

if __name__=='__main__': main()
