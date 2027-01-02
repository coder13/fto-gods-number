"""Find spare-turn transitions from a frozen body into the owned target region."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from global_checker_region_ingest import Region
from global_checker_target_ownership import Canonical
from model import corner_tree, identity, play, require, solved


def edge_transport(can, region):
    # Each owned edge has trivial stabilizer. Build inverse images of those
    # edges, retaining the unique symmetry that sends each back to its owner.
    result={}
    for edge in {b[:12] for b in region.bodies}:
        for g,(p,c) in enumerate(can.group):
            raw=bytearray(12)
            for j,v in enumerate(edge):
                raw[p[24+j]-24]=c.index(v)
            raw=bytes(raw)
            require(raw not in result, 'nonfree or overlapping edge orbit')
            result[raw]=g
    return result


def transitions(can,region,body,depth):
    edges=edge_transport(can,region)
    hits=[];counts=Counter()
    def visit(state,path):
        d=len(path);counts[d]+=1
        g=edges.get(state[24:36])
        if g is not None:
            aligned=can.apply(state,g)
            require(aligned[24:36] in {b[:12] for b in region.bodies}, 'edge transport')
            if aligned[24:] in region.body_ids:
                hits.append((path,g,region.body_ids[aligned[24:]]))
        if d<depth:
            for m in range(16):
                visit(play(state,(m,)),path+(m,))
    visit(solved[:24]+body,())
    return hits,counts


def corner_action_audit(can, paths):
    # A path followed by a symmetry acts on corner labels independently
    # of the body. Check each distinct such action on the whole corner orbit.
    signatures=set()
    for path,g,_ in paths:
        q=play(identity,path)
        p,c=can.group[g]
        src=bytes(q[p[i]] for i in range(24))
        col=bytes(c[:8])
        require(all(i<24 for i in src) and sorted(col)==list(range(8)),
                'corner projection')
        signatures.add((src,col))
    corners=corner_tree()
    changed=sum(bytes(col[x[i]] for i in src)!=x
                for src,col in signatures for x in corners)
    return dict(distinct_actions=len(signatures),corner_assignments=len(corners),
                changed_action_assignment_pairs=changed)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('region',type=Path);p.add_argument('--body',type=int,required=True)
    p.add_argument('--depth',type=int,default=5)
    p.add_argument('--output',type=Path)
    a=p.parse_args();require(0<=a.depth<=5,'bounded depth')
    start=perf_counter()
    r=Region(a.region);can=Canonical()
    require(0<=a.body<len(r.bodies),'body index')
    hits,counts=transitions(can,r,r.bodies[a.body],a.depth)
    report=dict(paths=dict(counts),owned_transitions=len(hits),
                distinct_bodies=len({b for _,_,b in hits}),
                by_depth=dict(Counter(len(p) for p,_,_ in hits)),
                corner_actions=corner_action_audit(can,hits),
                seconds=perf_counter()-start,
                scope='Finite path and corner-action audit; no Lean or global coverage claim.')
    out=json.dumps(report,indent=2)+'\n'
    if a.output:a.output.write_text(out)
    print(out,end='')



if __name__=='__main__':main()
