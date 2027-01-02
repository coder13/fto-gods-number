"""Count shortest distances from a complete tight search, conditional on engine completeness."""
import argparse
from collections import Counter
import json
from pathlib import Path

from check_openings import reduced
from model import (corner_tree, identity, moves, play, require, solved, stabilizer,
                   step, frames)
from run import check_receipt, parse, read, receipt, validate


def histogram(folder):
    plan=read(folder/'plan.json')
    validate(plan)
    require(plan['orbit'] and not plan['pair'] and plan['split']==4
            and 4 <= plan['depth'] <= 23,'unsupported plan')
    base=plan['base']
    root=play(solved,parse(base))
    indices=reduced(base)[0]
    direct={}
    searches=[(folder,plan)]
    full=all(receipt(folder,i).is_file() for i in indices)
    if not full:
        require(plan['depth']==23,'incomplete shards')
        previous=folder.with_name(folder.name.removesuffix('.23')+'.22')
        earlier=read(previous/'plan.json')
        validate(earlier)
        require(earlier==dict(plan,depth=22),'incompatible earlier search')
        require(all(receipt(previous,i).is_file() for i in indices),'incomplete depth 22')
        searches.insert(0,(previous,earlier))
    for directory,p in searches:
        for i in indices:
            f=receipt(directory,i)
            if not f.is_file():
                continue
            for c,(_,raw) in check_receipt(p,i,read(f),root).items():
                word=parse(raw)
                if c not in direct or len(word)<len(direct[c]):
                    direct[c]=word
    actions=[]
    for p,c in stabilizer(base)[0]:
        inv=bytes(p.index(i) for i in identity)
        turns=[moves.index(step(inv,step(m,p))) for m in moves]
        actions.append((p,c,turns))
    distances={}
    universe=corner_tree()
    for key,word in sorted(direct.items(),key=lambda item:len(item[1])):
        x=bytes.fromhex(key)+root[24:]
        if x[:24] in distances:
            continue
        for p,c,turns in actions:
            y=step(c,step(x,p))
            require(y[24:]==root[24:] and y[:24] in universe,'bad symmetry')
            if y[:24] in distances:
                continue
            lifted=[turns[m] for m in word]
            require(play(y,lifted) in frames,'bad lifted witness')
            distances[y[:24]]=len(lifted)
    counts=Counter(distances.values())
    require(full or len(distances)==len(universe),'incomplete depth-23 witnesses')
    return dict(base=base,through=plan['depth'],shards=len(indices),
                searched_shards=sum(receipt(folder,i).is_file() for i in indices),
                complete_previous_depth=not full,
                counts=dict(sorted(counts.items())),
                beyond_or_unresolved=len(universe)-len(distances))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folders',type=Path,nargs='+')
    args=ap.parse_args()
    require(__debug__,'enable checks')
    for folder in args.folders:
        print(json.dumps(dict(folder=str(folder),**histogram(folder)),sort_keys=True),flush=True)


if __name__=='__main__':
    main()
