"""Search actual color states for shorter segments using meet in the middle."""
from itertools import product, islice
from collections import Counter
from short_receipts import receipts, moves, identity, play, frames

TAIL=bytes(range(60,256))
def main(window=7, limit=None):
    import sys
    actions={}
    for d in range((window-1)//2 + 1):
        for w in product(range(16),repeat=d):
            actions.setdefault(play(identity,w),w)
    forward=[(a,w) for a,w in actions.items()]
    backward=[(play(identity,tuple(m^8 for m in reversed(w))),w)
              for a,w in forward]
    if window % 2 == 0:
        backward_actions={}
        for d in range(window//2+1):
            for w in product(range(16),repeat=d):
                inv=tuple(m^8 for m in reversed(w))
                backward_actions.setdefault(play(identity,inv),w)
        backward=list(backward_actions.items())
    counts=Counter()
    improvements=[]
    source=((s,w) for s,w in receipts() if len(w)==23)
    for s,w in islice(source,limit):
        assert play(s,w) in frames
        trace=[s]
        for m in w:
            trace.append(play(trace[-1],(m,)))
        found=False
        for i in range(len(w)-window+1):
            start,end=trace[i],trace[i+window]
            table={}
            colors=start+TAIL
            for a,v in forward:
                table.setdefault(a.translate(colors),v)
            colors=end+TAIL
            for a,v in backward:
                left=table.get(a.translate(colors))
                if left is None: continue
                new=w[:i]+left+v+w[i+window:]
                if len(new)>=len(w): continue
                assert play(s,new) in frames
                improvements.append((s,new))
                counts[len(new)]+=1
                found=True
                break
            if found: break
        if not found: counts['unchanged']+=1
    print('half actions',len(forward),'results',dict(counts))
    print('verified improved words',len(improvements))
    return improvements

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 7,
         int(sys.argv[2]) if len(sys.argv)>2 else None)
