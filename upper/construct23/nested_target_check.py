"""Check the explicit nested certificates against the frozen panel, in its fixed frame."""
import argparse,json,re,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'lower/h200')]
from model import solved,play,undo,frames,group_actions,identity,moves,step
from extend23 import check

p=argparse.ArgumentParser()
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();t=time.monotonic()
s=(HERE/'MultiBody.lean').read_text()
def words(name,following):
    return json.loads(re.search(r'def '+name+r' : List \(List Move\) :=\s*(\[.*?\])\s*'+following,s,re.S).group(1))
tails=words('allTailWords','def edgeRising')
middle=words('middleWords','def middleWord')
inner=words('shortWords','def shortWord')
edge={play(solved,w)[24:36]:w for w in tails}
body={play(solved,w)[24:]:w for w in middle}
corner={play(solved,w):w for w in inner}
assert len(edge)==1585 and len(body)==97 and len(corner)==161
hits=[];nedge=nbody=0
actions=group_actions()
for l in (HERE/'symbolic-targets/long/residual.tsv').read_text().splitlines():
    key,raw=l.split();x=bytes.fromhex(raw)
    best=None
    for gi,(p,c) in enumerate(actions):
        y=bytes(x[j] for j in p).translate(c+bytes(range(60,256)))
        u=edge.get(y[24:36])
        if u is None:continue
        nedge+=1
        z=play(y,undo(u));v=body.get(z[24:])
        if v is None:continue
        nbody+=1
        q=play(z,undo(v));k=corner.get(q)
        if k is None:continue
        w=undo(u)+undo(v)+undo(k)
        assert len(w)<=23 and play(y,w)==solved
        inv=bytes(p.index(i) for i in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        backmap=tuple(rename.index(i) for i in range(16))
        w=[backmap[m] for m in w]
        assert play(x,w) in frames
        if best is None or (len(w),w)<(len(best[1]),best[1]):best=(gi,w)
    if best is not None:
        gi,w=best;check(x,w)
        hits.append(dict(key=key,action=gi,word=''.join(format(m,'x') for m in w)))
r=dict(edge_matches=nedge,body_matches=nbody,hits=hits,seconds=round(time.monotonic()-t,3),
       scope='Frozen 272-target panel, all 576 symmetry actions and explicit depth-three product. Counts of edge/body matches are target-action pairs. No distance exclusion.')
a.output.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r))
