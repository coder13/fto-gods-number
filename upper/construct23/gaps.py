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
    # The global gap index lists the least corner index in each missing
    # stabilizer orbit for near-complete families.
    corner_list=sorted(corner_tree())
    index={c:i for i,c in enumerate(corner_list)}
    touched=closed=removed=0
    details=[]
    for line in (ROOT/'lower/h200/results/global-return-gaps.tsv').open():
        raw,order,absent,*missing=line.split()
        body=bytes.fromhex(raw)
        if body not in corners_by_body:
            continue
        touched+=1
        stab=[(p,c) for p,c in ACTIONS
              if bytes(c[body[j-24]] for j in p[24:])==body]
        assert len(stab)==int(order)
        def rep(x):
            return min(index[bytes(c[x[j]] for j in p[:24])] for p,c in stab)
        hits={rep(x) for x in corners_by_body[body]}
        gaps=set(map(int,missing))
        assert all(rep(corner_list[i])==i for i in gaps)
        fixed=gaps & hits
        removed+=len(fixed)
        if fixed:
            details.append((raw,len(fixed),len(gaps)))
        if gaps <= hits:
            closed+=1
    print('near-complete families touched',touched,'missing orbits filled',removed,
          'families completed',closed)
    print('families with filled gaps',len(details))
    for row in details:
        print(*row,sep='\t')

if __name__=='__main__': main()
