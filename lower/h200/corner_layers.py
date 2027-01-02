"""Count by distance to solved corners, ignoring edges and centres only for the layer."""
from collections import Counter,deque
import json
from body_census import fixed_centres,fixed_edges
from extend23 import FIXTURE,read_parents,GEO
from audit_rows import physical_play
from model import corner_tree,frames,group_actions,moves,play,require,solved,step
from positive import stickers32,convert


def layers():
    dist={x[:24]:0 for x in frames}
    q=deque(dist)
    while q:
        x=q.popleft()
        for m in moves:
            y=step(x,m[:24])
            if y not in dist:
                dist[y]=dist[x]+1
                q.append(y)
    require(len(dist)==11520 and dist.keys()==corner_tree().keys(),'corner population')
    return dist


def census():
    require(__debug__,'enable assertion checks')
    from operator import itemgetter
    dist=layers()
    totals=Counter(dist.values())
    fix=Counter()
    for p,c in group_actions():
        # Every action preserves the distance to the 12 goal rows.
        pull=itemgetter(*p[:24])
        table=c+bytes(196)
        n=fixed_edges(p,c)*fixed_centres(p,c)
        local=Counter()
        for x,d in dist.items():
            y=bytes(pull(x)).translate(table)
            require(dist[y]==d,'action changed layer')
            if x==y:
                local[d]+=1
        for d,k in local.items():
            fix[d]+=k*n
    rows=[]
    for d,k in sorted(totals.items()):
        require(k%12==0 and fix[d]%576==0,'nonintegral orbit count')
        rows.append(dict(turns_to_align=d,corner_rows=k,relative_rows=k//12,
                         positions_mod_rotations=(k//12)*239500800*369600**2,
                         full_state_orbits=fix[d]//576))
    require(sum(r['full_state_orbits'] for r in rows)==654336112126691174304,'class count')
    require(sum(r['positions_mod_rotations'] for r in rows)==31408133379194880000000,
            'population count')
    examples={}
    for label,w in read_parents(FIXTURE/'parents.tsv'):
        x=play(solved,w)
        raw=physical_play(stickers32.SOLVED,w,GEO)
        require(convert.project(raw)==x,'independent model')
        examples[label]=dict(corner_distance=dist[x[:24]],matching_frames=[
            i for i,f in enumerate(frames) if f[:24]==x[:24]],
            face_triples=[''.join(map(str,raw[i:i+3])) for i in range(0,72,9)])
    return dict(layers=rows,examples=examples)


if __name__=='__main__':
    print(json.dumps(census(),indent=2))
