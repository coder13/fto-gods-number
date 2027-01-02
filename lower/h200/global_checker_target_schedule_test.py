"""Independent full-key controls for the streaming schedule."""
import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random

from global_checker_target_index import partition
from global_checker_target_ownership import Canonical
from global_checker_target_schedule import EDGES, PAIRS, load_edges, targets
from global_checker_target_shards import body_at
from model import corner_tree, require, solved


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edge_index',type=Path);p.add_argument('--output',type=Path)
    a=p.parse_args();edges=load_edges(a.edge_index);can=Canonical()
    rng=Random(230032);corners=sorted(corner_tree())
    # Include nonfree edges and uniformly sampled edge rows.
    ids=sorted(set([i for i,(_,h) in enumerate(edges) if h>=8][:4]
                   +rng.sample(range(EDGES),12)))
    counts=Counter()
    for i in ids:
        edge,h=edges[i]
        for rank in [0,1,PAIRS-1]+[rng.randrange(PAIRS) for _ in range(5)]:
            body=body_at(edge,rank)
            key,_=can.key(corners[0]+body)
            accepted=list(targets(can,edges,i,i+1,rank,rank+1))
            require(bool(accepted)==(key[24:]==body),'full body comparison')
            if accepted:
                _,_,b,s=accepted[0]
                require(b==body and s<=h,'body result')
                counts['accepted']+=1
            else:counts['noncanonical']+=1
            counts['edge_checks']+=1
    # Check the corner quotient on one accepted free and nonfree body.
    for htest in (1,48):
        i=next(i for i,(_,h) in enumerate(edges) if h==htest)
        _,_,b,h=next(targets(can,edges,i,i+1,0,PAIRS))
        mapping,orbits,actual=partition(can,b,corners)
        require(actual==h,'corner stabilizer')
        for j in rng.sample(range(len(corners)),12):
            key,_=can.key(corners[j]+b)
            require(key==corners[mapping[j]]+b,'full corner comparison')
        counts['corner_partitions']+=1
    report=dict(edge_rows=len(edges),edge_mass=sum(576//h for _,h in edges),
                controls=dict(counts),scope='Bounded controls only.')
    s=json.dumps(report,indent=2)+'\n'
    if a.output:a.output.write_text(s)
    print(s,end='')


if __name__=='__main__':main()
