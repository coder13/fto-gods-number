"""Independent enumeration of labelled corner actions and full family replay."""
from model import moves,solved,identity,step,frames,require,group_actions
from pathlib import Path
from collections import Counter
import sys

def run(path):
    queue=[identity[:24]]
    seen=set(queue)
    for x in queue:
        for m in moves:
            y=step(x,m[:24])
            if y not in seen:
                seen.add(y)
                queue.append(y)
    corners=sorted({step(solved,p) for p in queue})
    require(len(corners)==len(seen)==11520,'bijective corner orbit')
    lines=Path(path).read_text().splitlines()
    body=bytes(24+int(i,16) for i in '63142750a89b')+solved[36:]
    require(lines[0]=='FTO1 '+body.hex() and len(lines)==11521,'header')
    lengths=Counter()
    goals=Counter()
    for c,w in zip(corners,lines[1:],strict=True):
        y=c+body
        require(len(w)<=23,'budget')
        for i in w:y=step(y,moves[int(i,16)])
        goals[frames.index(y)]+=1
        lengths[len(w)]+=1
    stab=[(p,c) for p,c in group_actions() if step(c,step(solved[:24]+body,p))[24:]==body]
    classes={min(step(c,step(x,p[:24])) for p,c in stab) for x in corners}
    print('stabilizer',len(stab),'corner classes',len(classes))
    print('lengths',dict(sorted(lengths.items())),'frames',dict(sorted(goals.items())))
if __name__=='__main__':run(sys.argv[1])
