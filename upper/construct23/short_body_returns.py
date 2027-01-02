"""Meet-in-the-middle census of labelled-body returns through seven turns.

Same-face normalization suffices. A word of length at most seven splits
into a prefix of at most three and an inverse suffix of at most four.
"""
import argparse
from collections import defaultdict, Counter
import json
from pathlib import Path
from universal_corners import identity, play, undo, fmt
from model import moves, step

def words(n):
    def visit(p,w):
        yield p,w
        if len(w)<n:
            for m in range(16):
                if not w or w[-1]%8 != m%8:
                    yield step(p,moves[m]),w+(m,)
    return visit(identity,())

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    left=defaultdict(list)
    for s,w in words(3):
        left[s[24:]].append((s[:24],w))
    actions={}
    matches=0
    for t,v in words(4):
        for _,u in left.get(t[24:],()):
            w=u+tuple(undo(v))
            if len(w)>7:
                continue
            matches+=1
            s=play(identity,w)
            assert s[24:]==identity[24:]
            if s[:24]==identity[:24]:
                continue
            old=actions.get(s[:24])
            if old is None or (len(w),w)<(len(old),old):
                actions[s[:24]]=w
    report=dict(matches=matches,nonidentity=len(actions),
                costs=dict(sorted(Counter(map(len,actions.values())).items())),
                scope='Labelled edge and center sites fixed pointwise, from the identity. Same-face-normalized words through 7 turns.')
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':
    main()
