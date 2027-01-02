"""Reconstruct two short paths at each meeting and check every transported row."""
import argparse
from collections import Counter
from pathlib import Path
from extend23 import check, inverse, rename
from model import corner_tree, frames, group_actions, play, require, rotations, solved, step, undo
from run import fmt
from twist_packed import decode, trace


def recover(folder, radius):
    raw = (folder/'model').read_bytes()
    acts = group_actions()
    cs = sorted(corner_tree())
    offset = 60*19 + 24*len(cs) + 120*len(acts)
    require(len(raw)==offset+13*416888+240 and raw[:60]==solved,'model layout')
    edges = [(raw[j:j+12],raw[j+12]) for j in range(offset,offset+13*416888,13)]
    sym = [(p,c) for p,c in acts if step(c,step(solved,p))[24:]==solved[24:]]
    require(len(sym)==48,'stabilizer')
    best = {solved:[]}
    seeds = {}
    for line in (folder/f'pairs{radius}').read_text().splitlines():
        i,g,a,b,*data = map(int,line.split())
        require(0<=i<len(cs) and 0<=g<len(acts) and 0<=a<=radius and 0<=b<=radius
                and len(data)==2*(a+b+2),'pair fields')
        rows = [decode(e,v,edges,cs) for e,v in zip(data[::2],data[1::2],strict=True)]
        x = rows[0]
        p,c = acts[g]
        y = step(c,step(rows[a+1],p))
        require(x[24:]==y[24:],'mismatched meeting')
        f,u = trace(x,rows[:a+1])
        _,v = trace(y,rows[a+1:])
        r = inverse(rotations[frames.index(f)])
        z = step(play(y,u),r)
        w = rename(r,undo(u)+v)
        require(z[24:]==solved[24:] and len(w)==a+b,'frame')
        check(z,w,2*radius)
        images = {}
        for p,c in sym:
            t = step(c,step(z,p))
            solution = rename(p,w)
            if t not in images or solution<images[t]:
                images[t] = solution
        canonical = min(images)
        require(canonical==cs[i]+solved[24:] and best.keys().isdisjoint(images),'product')
        seeds[canonical] = images[canonical]
        best.update(images)
    for x,w in best.items():
        check(x,w,2*radius)
    (folder/f'seeds{radius}.tsv').write_text(''.join(
        f'{x.hex()}\t{fmt(w)}\n' for x,w in sorted(seeds.items())))
    print('orbits',len(seeds)+1,'rows',len(best),'lengths',sorted(Counter(map(len,best.values())).items()))
    missing = [i for i,t in enumerate(cs) if t+solved[24:] not in best]
    print('missing',len(missing),missing[:12])
    if not missing:
        (folder/f'ledger{radius}.txt').write_text('FTO1 '+solved[24:].hex()+'\n'+
            ''.join(fmt(best[t+solved[24:]])+'\n' for t in cs))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('radius',type=int,choices=range(1,11))
    args = parser.parse_args()
    recover(args.folder,args.radius)
