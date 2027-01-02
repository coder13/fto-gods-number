"""Stabilizer-aware corner partition for a canonical checker target body."""
import argparse
from collections import Counter
import json
from pathlib import Path

from global_checker_target_ownership import Canonical
from model import corner_tree, play, require, solved


def partition(can, body, corners):
    """Return corner representative indices, multiplicities and full orbit sizes.

    Input body must be minimal among its 576 images. Each representative is
    the least corner index in its body-stabilizer orbit.
    """
    require(len(body)==36,'body size')
    probe=corners[0]+body
    images=[can.apply(probe,g)[24:] for g in range(576)]
    require(min(images)==body,'noncanonical body')
    stab=[g for g,b in enumerate(images) if b==body]
    require(576%len(stab)==0,'body orbit size')
    index={c:i for i,c in enumerate(corners)}
    assigned=[None]*len(corners);orbits=[]
    for i,c in enumerate(corners):
        if assigned[i] is not None:continue
        images={can.apply(c+body,g) for g in stab}
        require(all(x[24:]==body and x[:24] in index for x in images),'corner action')
        ids={index[x[:24]] for x in images}
        require(min(ids)==i and all(assigned[j] is None for j in ids),'orbit partition')
        require(len(stab)%len(ids)==0,'orbit stabilizer')
        for j in ids:assigned[j]=i
        orbits.append((i,len(ids),(576//len(stab))*len(ids)))
    require(all(i is not None for i in assigned) and sum(n for _,n,_ in orbits)==len(corners),
            'corner partition completeness')
    # Burnside on the body stabilizer gives an independent count.
    fixed=sum(sum(can.apply(c+body,g)[:24]==c for c in corners) for g in stab)
    require(fixed==len(stab)*len(orbits),'Burnside count')
    return assigned,orbits,len(stab)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    can=Canonical();corners=sorted(corner_tree())
    rows=[]
    for label,raw in [('solved',solved),('ordinary',play(solved,[0,3,5,8,2,11,4,14,6,1,9,12,7]))]:
        key,_=can.key(raw);body=key[24:]
        mapping,orbits,h=partition(can,body,corners)
        for i in (0,1,19,100,11519):
            k,_=can.key(corners[i]+body)
            require(k==corners[mapping[i]]+body,'full canonical comparison')
        rows.append(dict(label=label,body=body.hex(),body_stabilizer=h,
                         corner_classes=len(orbits),
                         corner_orbit_sizes=dict(sorted(Counter(n for _,n,_ in orbits).items())),
                         full_orbit_sizes=dict(sorted(Counter(n for _,_,n in orbits).items()))))
    report=dict(controls=rows,scope='Exact finite controls; no global enumeration.')
    out=json.dumps(report,indent=2)+'\n'
    if a.output:a.output.write_text(out)
    print(out,end='')


if __name__=='__main__':main()
