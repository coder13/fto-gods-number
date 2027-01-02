"""Measure equal-cost short substitutions within certified scramble words.

Only body-preserving substitutions at the actual intermediate state are used.
The resulting full states are replayed, deduplicated, and indexed by body/corner.
"""
from collections import Counter
from itertools import product
from operator import itemgetter
from pathlib import Path
import hashlib
import sys
import time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from short_receipts import play,frames,moves
from model import undo
from extend23 import check

def sha(s): return hashlib.sha256(s).hexdigest()
def main(folder,width=2):
    assert width in (2,3)
    start=time.monotonic()
    targets={k:bytes.fromhex(v) for k,v in (l.split() for l in (folder/'targets.tsv').read_text().splitlines())}
    words={}
    for file in ('words.tsv','retry.tsv'):
        for l in (folder/file).read_text().splitlines():
            k,w=l.split(); assert k not in words;words[k]=tuple(int(m,16) for m in w)
    assert set(words)<=set(targets)
    from prepare import table
    body_table=table('bodies.tsv')
    selected={int(l.split()[0]) for l in (folder/'bodies.tsv').read_text().splitlines()}
    bodies={body_table[b]:b for b in selected}
    corners={v:i for i,v in table('corners.tsv').items()}
    # Pair actions in execution order, body and corner sites included.
    from model import step
    from model import identity
    pairs=[]
    for seq in product(range(16),repeat=width):
        if any(a%8==b%8 for a,b in zip(seq,seq[1:])): continue
        perm=play(identity,seq)
        pairs.append((seq,itemgetter(*perm)))
    offered={}; counts=Counter()
    for k,w in words.items():
        s=targets[k];assert sha(s)==k and len(w)<=23
        goal=play(s,w);assert goal in frames
        scramble=tuple(undo(w))
        x=goal
        for j in range(len(scramble)-width+1):
            mid=play(x,scramble[j:j+width])
            counts['windows']+=1
            for pair,get in pairs:
                y=bytes(get(x))
                if y[24:]!=mid[24:] or y[:24]==mid[:24]: continue
                counts['body_equal_corner_changed']+=1
                t=play(y,scramble[j+width:])
                body=bodies.get(t[24:]); corner=corners.get(t[:24])
                if body is None or corner is None: continue
                counts['selected_body_offers']+=1
                tid=sha(t)
                if tid in targets or tid in offered: continue
                sol=tuple(undo(scramble[:j]+pair+scramble[j+width:]))
                assert len(sol)<=23 and play(t,sol) in frames
                check(t,sol)
                offered[tid]=(body,corner,t,sol)
            x=play(x,(scramble[j],))
    with (folder/f'splice-{width}.tsv').open('w') as f:
        for k,(b,c,s,w) in sorted(offered.items()):
            print(k,b,c,s.hex(),''.join(format(m,'x') for m in w),sep='\t',file=f)
    print('sources',len(words),'counts',dict(counts),'new full states',len(offered),
          'seconds',round(time.monotonic()-start,3))
if __name__=='__main__': main(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 2)
