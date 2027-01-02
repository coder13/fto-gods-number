"""Find shorter labelled actions inside saved global 23-turn solutions."""
from collections import Counter
from itertools import product
from functools import lru_cache
from short_receipts import receipts, ROOT, moves, identity, play, frames

TAIL=bytes(range(60,256))
def action(w):
    return play(identity,w)
def inv(p):
    return bytes(p.index(i) for i in range(60))+TAIL

def main():
    halves={}
    for n in range(4):
        for w in product(range(16),repeat=n):
            a=action(w)
            halves.setdefault(a,w)
    lookup=[(inv(a),w) for a,w in halves.items()]
    right=dict(halves)
    for w in product(range(16),repeat=4):
        right.setdefault(action(w),w)
    lookup=[(inv(a),w) for a,w in right.items()]
    @lru_cache(maxsize=100000)
    def shorter(u):
        target=action(u)
        best=None
        for inverse,left in lookup:
            suffix=right.get(target.translate(inverse))
            if suffix is not None:
                v=left+suffix
                if len(v)<len(u) and (best is None or (len(v),v)<(len(best),best)):
                    assert action(v)==target
                    best=v
        return best
    assert shorter((0,)*9) == ()
    counts=Counter()
    rules={}
    neighbors=set()
    for s,w in receipts():
        assert play(s,w) in frames
        if len(w)!=23: continue
        v=w
        for i in range(len(v)-8):
            u=v[i:i+9]
            replacement=shorter(u)
            if replacement is not None:
                rules[u]=replacement
                v=v[:i]+replacement+v[i+9:]
                break
        counts[len(v)]+=1
        assert play(s,v) in frames
        if len(v)<=22:
            for m in range(16):
                x=play(s,(m,))
                assert play(x,(m^8,)+v) in frames
                neighbors.add(x)
    print('source lengths after search',sorted(counts.items()),
          'distinct replacement rules',len(rules),'neighbor starts',len(neighbors))
    print('half actions',len(halves),'distinct windows tested',shorter.cache_info())
    for u,v in sorted(rules.items()):
        print(''.join(format(m,'x') for m in u),''.join(format(m,'x') for m in v))
    return neighbors

if __name__=='__main__': main()
