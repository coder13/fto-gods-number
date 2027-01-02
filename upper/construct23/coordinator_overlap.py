"""Exact fixed-frame intersection of two independently certified products."""
import argparse,json,re,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'lower/h200')]
from model import solved,identity,play,step,undo
p=argparse.ArgumentParser()
p.add_argument('coordinator',type=Path)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();start=time.monotonic()
ours=(HERE/'MultiBody.lean').read_text()
theirs=a.coordinator.read_text()
def words(text,name,nextdef):
    return json.loads(re.search(r'def '+name+r' : List \(List Move\) :=\s*(\[.*?\])\s*def '+nextdef,text,re.S).group(1))
u,v,w,z=[words(theirs,n+'Words',n) for n in 'uvwz']
# z is followed by a theorem after its definition
outer=words(ours,'allTailWords','edgeRising')
middle=words(ours,'middleWords','middleWord')
inner=words(ours,'shortWords','shortWord')
edge={play(solved,x)[24:36]:x for x in outer}
body={play(solved,x)[24:]:x for x in middle}
corner={play(solved,x) for x in inner}
zs=[play(solved,x) for x in z]
assert len(edge)==len(outer) and len(body)==len(middle) and len(corner)==len(inner)
middle_states=[(b,c,play(solved,c+b)) for b in v for c in w]
edge_matches=body_matches=overlap=0
for t in u:
    own=edge.get(play(solved,t)[24:36])
    if own is None:continue
    edge_matches+=1
    for vb,wb,mid in middle_states:
        target=play(mid,t+undo(own))
        m=body.get(target[24:])
        if m is None:continue
        body_matches+=1
        perm=play(identity,wb+vb+t+undo(own)+undo(m))
        for base in zs:
            if step(base,perm) in corner:overlap+=1
r=dict(coordinator_edge_matches=edge_matches,matching_edge_middle_pairs=body_matches,
       full_state_intersection=overlap,ours=len(outer)*len(middle)*len(inner),
       seconds=round(time.monotonic()-start,3),
       scope='Exact fixed-frame intersection with coordinator Concrete.lean ordered product; native audit using separately injective factors. No symmetry quotient or global novelty claim.')
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
