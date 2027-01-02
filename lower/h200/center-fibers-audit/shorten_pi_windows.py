"""Search exact labelled replacements for short windows of Pi's witnesses."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import random
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import identity,moves,play,step,frames
from extend23 import check


def inverse(p):
    return bytes(p.index(i) for i in range(len(p)))


def main():
    # Complete labelled balls. Every word of length <=8 splits into <=4+4.
    ball={identity:()}
    frontier=[identity]
    prefixes=[(identity,())]
    for d in range(1,5):
        nxt=[]
        for p in frontier:
            for m,q in enumerate(moves):
                v=step(p,q)
                if v not in ball:
                    w=ball[p]+(m,)
                    ball[v]=w
                    nxt.append(v)
                    if d<=4:prefixes.append((inverse(v),w))
        frontier=nxt
    @lru_cache(maxsize=100000)
    def replacement(p,limit):
        direct=ball.get(p)
        if direct is not None and len(direct)<limit:return direct
        best=None
        for pi,pw in prefixes:
            if len(pw)>=limit or (best is not None and len(pw)>=len(best)):break
            q=p.translate(pi+bytes(196))
            suffix=ball.get(q)
            if suffix is None:continue
            w=pw+suffix
            if len(w)<limit and (best is None or len(w)<len(best)):
                assert play(identity,w)==p
                best=w
        return best

    def optimize(word):
        word=tuple(word)
        while True:
            # Dynamic programming chooses disjoint replacements of windows.
            n=len(word)
            costs=[0]*(n+1)
            paths=[()]*(n+1)
            for end in range(1,n+1):
                costs[end]=costs[end-1]+1
                paths[end]=paths[end-1]+(word[end-1],)
                for size in range(2,min(9,end)+1):
                    start=end-size
                    w=replacement(play(identity,word[start:end]),size)
                    if w is not None and costs[start]+len(w)<costs[end]:
                        costs[end]=costs[start]+len(w)
                        paths[end]=paths[start]+w
            if costs[n]==n:return word
            new=paths[n]
            assert len(new)<n and play(identity,new)==play(identity,word)
            word=new

    assert len(optimize((0,7,8)))==1
    rng=random.Random(20270106)
    for _ in range(40):
        w=tuple(rng.randrange(16) for _ in range(5))
        v=optimize(w)
        p=play(identity,w)
        assert play(identity,v)==p
        if p in ball:assert len(v)==len(ball[p])
    with gzip.open(HERE/'pi-panel-receipts.jsonl.gz','rb') as f:raw=f.read()
    src=json.loads((HERE/'pi-panel-receipts-source.json').read_text())
    assert sha256(raw).hexdigest()==src['sha256']
    receipts=[json.loads(line) for line in raw.splitlines()]
    before,after=Counter(),Counter()
    improved=[]
    for r in receipts:
        if r['status']!='verified':continue
        state=bytes.fromhex(r['state'])
        w=tuple(int(c,16) for c in r['word'])
        assert len(w)==r['cost'] and play(state,w) in frames
        v=optimize(w)
        assert play(state,v)==play(state,w)
        check(state,v,23)
        before[len(w)]+=1
        after[len(v)]+=1
        if len(v)<len(w):
            improved.append(dict(id=r['id'],old_cost=len(w),new_cost=len(v),
                                 word=''.join(format(m,'x') for m in v)))
    print(json.dumps(dict(source_sha256=src['sha256'],targets=len(receipts),
        ball_sizes_by_depth=dict(sorted(Counter(map(len,ball.values())).items())),
        controls=41,before=dict(sorted(before.items())),after=dict(sorted(after.items())),
        improved=len(improved),improved_witnesses=improved,
        scope='Exact labelled replacements of contiguous windows of at most nine turns. '
              'All resulting words are dual-replayed. Unknowns remain unknown. '
              'No full-state optimality claim.'),indent=2))


if __name__=='__main__':
    main()
