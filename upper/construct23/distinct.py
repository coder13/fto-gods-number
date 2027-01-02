"""Count distinct oriented starts against sequential propagation on the same ledgers."""
from two_turn import ROOT, candidates, corner_tree, gzip, play, frames, simplify_neighbor
from operator import itemgetter

def main():
    corners=sorted(corner_tree())
    from model import moves
    pair={(a,b):itemgetter(*(play(bytes(range(60)),(b^8,a^8))))
          for a in range(16) for b in range(16)}
    baseline=set()
    proposed=set()
    for path in sorted((ROOT/'lower/h200/results/neighbors-20261231').glob('*.txt.gz')):
        with gzip.open(path,'rt') as f:
            _,body=f.readline().split()
            body=bytes.fromhex(body)
            words=f.read().splitlines()
        for c,line in zip(corners,words,strict=True):
            w=tuple(int(x,16) for x in line)
            state=c+body
            # Only length-23 sources are considered for both methods.
            if len(w)!=23:
                continue
            for b in range(16):
                v=simplify_neighbor(b,w,True)
                if v is None:
                    continue
                for a in range(16):
                    if simplify_neighbor(a,v,True) is not None:
                        baseline.add(bytes(pair[a,b](state)))
            for a,b,_ in candidates(w[:3],len(w)):
                proposed.add(bytes(pair[a,b](state)))
    print('distinct sequential',len(baseline),'proposed',len(proposed),
          'additional',len(proposed-baseline),'overlap',len(proposed & baseline))

if __name__=='__main__':
    main()
