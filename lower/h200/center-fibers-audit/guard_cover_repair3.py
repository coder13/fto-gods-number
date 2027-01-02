"""Search all three-orbit replacements of a near-cover."""
from itertools import combinations
import argparse
import json
from pathlib import Path

from guard_cover_smt import model


def bits(x):
    while x:
        b=x & -x
        yield b.bit_length()-1
        x-=b


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('start',type=Path)
    args=ap.parse_args()
    initial=json.loads(args.start.read_text())
    reps,sets=model()
    ids={(s,i):n for n,(s,i,_) in enumerate(reps)}
    chosen=[ids[r['side'],r['index']] for r in initial['representatives']]
    masks=[sum(1<<j for j in s) for s in sets]
    n=len(masks)
    full=(1<<n)-1
    all_candidates=(1<<n)-1
    inv=[0]*n
    for i,s in enumerate(sets):
        for j in s:inv[j]|=1<<i
    def union(sel):
        v=0
        for i in sel:v|=masks[i]
        return v
    def rare(m,available):
        return min((inv[j]&available for j in bits(m)),key=int.bit_count)
    found=None
    for removed in combinations(range(len(chosen)),3):
        keep=[i for j,i in enumerate(chosen) if j not in removed]
        missing=full^union(keep)
        available=all_candidates
        for i in keep:available &= ~(1<<i)
        if not missing:
            found=keep
            break
        for a in bits(rare(missing,available)):
            m1=missing & ~masks[a]
            av1=available & ~(1<<a)
            if not m1:
                found=keep+[a]
                break
            for b in bits(rare(m1,av1)):
                m2=m1 & ~masks[b]
                av2=av1 & ~(1<<b)
                if not m2:
                    found=keep+[a,b]
                    break
                possible=av2
                for j in bits(m2):
                    possible &= inv[j]
                    if not possible:break
                if possible:
                    c=(possible & -possible).bit_length()-1
                    found=keep+[a,b,c]
                    break
            if found is not None:break
        if found is not None:break
    result=found or chosen
    missing=(full^union(result)).bit_count()
    print(json.dumps(dict(status='covered' if not missing else 'partial',
        limit=len(chosen),uncovered_orbits=missing,partition_orbits=n,
        representatives=[dict(side=reps[i][0],index=reps[i][1],size=reps[i][2]) for i in result],
        scope='Exhaustive up to three replacements of the supplied cover, not a global optimum.'
    ),indent=2))


if __name__=='__main__':main()
